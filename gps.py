from flask import Blueprint, request, jsonify, session
from database import get_db
import logging

logger = logging.getLogger(__name__)
gps_bp = Blueprint("gps", __name__)

def is_valid_coordinate(lat: float, lng: float) -> bool:
    return -90 <= lat <= 90 and -180 <= lng <= 180

@gps_bp.route("/gps/update", methods=["POST"])
def update_location():
    driver_id = session.get("driver_id")
    if not driver_id:
        return jsonify({"error": "Not logged in"}), 401

    data = request.json
    try:
        lat = float(data.get("latitude"))
        lng = float(data.get("longitude"))
    except (TypeError, ValueError):
        return jsonify({"error": "latitude and longitude must be numbers"}), 400

    if not is_valid_coordinate(lat, lng):
        return jsonify({"error": f"Invalid coordinates: ({lat}, {lng})"}), 400

    db = get_db()
    trip = db.execute(
        "SELECT id FROM trips WHERE driver_id = ? AND status = 'active'", (driver_id,)
    ).fetchone()

    if not trip:
        db.close()
        return jsonify({"error": "No active trip. Start a trip before sending GPS."}), 400

    db.execute(
        "INSERT INTO gps_logs (trip_id, latitude, longitude) VALUES (?, ?, ?)",
        (trip["id"], lat, lng)
    )
    db.commit()
    db.close()
    return jsonify({"message": "Location saved", "lat": lat, "lng": lng})

@gps_bp.route("/gps/latest/<bus_id>", methods=["GET"])
def latest_location(bus_id: str):
    """Get the latest GPS position for a bus (for student-facing map)."""
    db = get_db()
    result = db.execute("""
        SELECT g.latitude, g.longitude, g.timestamp, t.bus_id
        FROM gps_logs g
        JOIN trips t ON g.trip_id = t.id
        WHERE t.bus_id = ? AND t.status = 'active'
        ORDER BY g.timestamp DESC LIMIT 1
    """, (bus_id,)).fetchone()
    db.close()

    if not result:
        return jsonify({"message": "No active GPS data for this bus"}), 404

    return jsonify(dict(result))
