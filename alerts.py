from flask import Blueprint, jsonify, session
from database import get_db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
alerts_bp = Blueprint("alerts", __name__)

@alerts_bp.route("/alert/emergency", methods=["POST"])
def emergency_alert():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    db = get_db()
    trip = db.execute(
        "SELECT id FROM trips WHERE driver_id = ? AND status = 'active'", (driver_id,)
    ).fetchone()

    try:
        db.execute(
            "INSERT INTO emergency_alerts (driver_id, trip_id) VALUES (?, ?)",
            (driver_id, trip["id"] if trip else None)
        )
        db.commit()
    except Exception as e:
        db.close()
        logger.critical("FAILED to save emergency alert for driver %s: %s", driver_id, e)
        return jsonify({"error": "Failed to save alert. Contact admin immediately."}), 500

    db.close()
    logger.critical("EMERGENCY ALERT from driver %s at %s", driver_id, datetime.now())
    return jsonify({"message": "Emergency alert sent. Admin has been notified."})

@alerts_bp.route("/alert/list", methods=["GET"])
def list_alerts():
    """Admin endpoint — list all unresolved emergency alerts."""
    db = get_db()
    alerts = db.execute(
        "SELECT * FROM emergency_alerts WHERE resolved = 0 ORDER BY timestamp DESC"
    ).fetchall()
    db.close()
    return jsonify({"alerts": [dict(a) for a in alerts]})

@alerts_bp.route("/alert/resolve/<int:alert_id>", methods=["POST"])
def resolve_alert(alert_id: int):
    db = get_db()
    db.execute("UPDATE emergency_alerts SET resolved = 1 WHERE id = ?", (alert_id,))
    db.commit()
    db.close()
    return jsonify({"message": f"Alert {alert_id} marked as resolved"})
