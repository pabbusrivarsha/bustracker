from flask import Blueprint, request, jsonify, session
from database import get_db
from datetime import datetime
import logging

logger = logging.getLogger(__name__)
trip_bp = Blueprint("trip", __name__)

def get_active_trip(driver_id: str):
    db = get_db()
    trip = db.execute(
        "SELECT * FROM trips WHERE driver_id = ? AND status = 'active'", (driver_id,)
    ).fetchone()
    db.close()
    return trip

@trip_bp.route("/trip/start", methods=["POST"])
def start_trip():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    if get_active_trip(driver_id):
        return jsonify({"error": "A trip is already active. End it before starting a new one."}), 409

    data = request.json
    bus_id = data.get("bus_id")
    route_id = data.get("route_id")

    if not bus_id or not route_id:
        return jsonify({"error": "bus_id and route_id are required"}), 400

    db = get_db()
    db.execute(
        "INSERT INTO trips (driver_id, bus_id, route_id, start_time, status) VALUES (?, ?, ?, ?, 'active')",
        (driver_id, bus_id, route_id, datetime.now())
    )
    db.commit()
    db.close()
    logger.info("Trip started by driver %s on bus %s", driver_id, bus_id)
    return jsonify({"message": "Trip started successfully"})

@trip_bp.route("/trip/end", methods=["POST"])
def end_trip():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    if not get_active_trip(driver_id):
        return jsonify({"error": "No active trip found"}), 404

    db = get_db()
    db.execute(
        "UPDATE trips SET end_time = ?, status = 'completed' WHERE driver_id = ? AND status = 'active'",
        (datetime.now(), driver_id)
    )
    db.commit()
    db.close()
    logger.info("Trip ended by driver %s", driver_id)
    return jsonify({"message": "Trip ended successfully"})

@trip_bp.route("/trip/status", methods=["POST"])
def update_status():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    data = request.json
    status = data.get("status")
    allowed = ["on_time", "delayed", "reached"]

    if status not in allowed:
        return jsonify({"error": f"Status must be one of: {allowed}"}), 400

    trip = get_active_trip(driver_id)
    if not trip:
        return jsonify({"error": "No active trip"}), 404

    db = get_db()
    db.execute(
        "INSERT INTO bus_status (trip_id, driver_id, status) VALUES (?, ?, ?)",
        (trip["id"], driver_id, status)
    )
    db.commit()
    db.close()
    return jsonify({"message": f"Status updated to {status}"})

@trip_bp.route("/trip/current", methods=["GET"])
def current_trip():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    trip = get_active_trip(driver_id)
    if not trip:
        return jsonify({"message": "No active trip", "trip": None})

    return jsonify({"trip": dict(trip)})
