from flask import Blueprint, request, jsonify, session
from database import get_db
import hashlib
import logging

logger = logging.getLogger(__name__)
auth_bp = Blueprint("auth", __name__)

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

@auth_bp.route("/login", methods=["POST"])
def login():
    data = request.json
    driver_id = data.get("driver_id")
    password = data.get("password")

    if not driver_id or not password:
        return jsonify({"error": "driver_id and password are required"}), 400

    db = get_db()
    driver = db.execute(
        "SELECT * FROM drivers WHERE id = ? AND is_active = 1", (driver_id,)
    ).fetchone()
    db.close()

    if not driver or driver["password_hash"] != hash_password(password):
        logger.warning("Failed login attempt for driver_id: %s", driver_id)
        return jsonify({"error": "Invalid credentials"}), 401

    session["driver_id"] = driver_id
    logger.info("Driver %s logged in", driver_id)
    return jsonify({"message": "Login successful", "driver_id": driver_id})

@auth_bp.route("/logout", methods=["POST"])
def logout():
    driver_id = session.pop("driver_id", None)
    logger.info("Driver %s logged out", driver_id)
    return jsonify({"message": "Logged out"})

@auth_bp.route("/register", methods=["POST"])
def register():
    """Register a new driver (admin use)."""
    data = request.json
    driver_id = data.get("driver_id")
    name = data.get("name")
    password = data.get("password")
    bus_id = data.get("bus_id")

    if not all([driver_id, name, password]):
        return jsonify({"error": "driver_id, name, and password are required"}), 400

    db = get_db()
    existing = db.execute("SELECT id FROM drivers WHERE id = ?", (driver_id,)).fetchone()
    if existing:
        db.close()
        return jsonify({"error": "Driver ID already exists"}), 409

    db.execute(
        "INSERT INTO drivers (id, name, password_hash, bus_id) VALUES (?, ?, ?, ?)",
        (driver_id, name, hash_password(password), bus_id)
    )
    db.commit()
    db.close()
    return jsonify({"message": "Driver registered successfully"}), 201
