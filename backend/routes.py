
from flask import Blueprint, request, jsonify

from backend.services import (
    register_incident,
    fetch_incidents,
    change_incident_status,
    process_sensor_batch,
    confirm_accident
)

api = Blueprint("api", __name__)


# Backend Health Check
@api.route("/api/health", methods=["GET"])
def health_check():
    return jsonify({
        "status": "online",
        "project": "RoadResQ",
        "message": "Backend is working"
    }), 200


# Sensor Batch Detection
@api.route("/api/sensors/batch", methods=["POST"])
def detect_sensor_batch():
    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    samples = data.get("samples")

    if not isinstance(samples, list) or not samples:
        return jsonify({"error": "Samples must be a non-empty list"}), 400

    for sample in samples:
        if not isinstance(sample, dict):
            return jsonify({"error": "Each sample must be an object"}), 400

        if "timestamp" not in sample:
            return jsonify({"error": "Timestamp missing from sample"}), 400

        if "acceleration" not in sample or "gyroscope" not in sample:
            return jsonify({
                "error": "Acceleration and gyroscope data required"
            }), 400

    latitude = data.get("latitude")
    longitude = data.get("longitude")

    session_id = data.get("session_id")

    result = process_sensor_batch(
        samples,
        latitude=latitude,
        longitude=longitude,
        session_id=session_id
    )
    return jsonify(result), 200


# Confirm Accident After Countdown
@api.route("/api/incidents/confirm", methods=["POST"])
def confirm_accident_route():

    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    if not data.get("session_id"):
        return jsonify({"error": "Session ID is required"}), 400

    if not data.get("timestamp"):
        return jsonify({"error": "Timestamp is required"}), 400

    result, status_code = confirm_accident(data)

    return jsonify(result), status_code


# Get All Incidents
@api.route("/api/incidents", methods=["GET"])
def get_incidents_route():
    return jsonify(fetch_incidents()), 200


# Update Incident Status
@api.route("/api/incidents/<int:incident_id>/status", methods=["PUT"])
def update_status_route(incident_id):
    data = request.get_json(silent=True)

    if not data or "status" not in data:
        return jsonify({"error": "Status is required"}), 400

    change_incident_status(incident_id, data["status"])

    return jsonify({
        "message": "Incident status updated successfully"
    }), 200
# Manual Emergency Alert
@api.route("/api/alerts", methods=["POST"])
def create_emergency_alert():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid JSON request"}), 400

    location = data.get("location", {})

    if not isinstance(location, dict):
        return jsonify({"error": "Invalid location data"}), 400

    latitude = location.get("latitude")
    longitude = location.get("longitude")

    if latitude is None or longitude is None:
        return jsonify({"error": "GPS coordinates are required"}), 400

    from backend.services import register_incident

    result = register_incident({
        "sensor_id": "manual_emergency",
        "severity": "HIGH",
        "latitude": latitude,
        "longitude": longitude,
        "timestamp": data.get("timestamp_ms"),
        "reason": "Manual emergency alert triggered by user."
    })

    return jsonify({
        "message": "Emergency alert registered successfully.",
        "incident_id": result["incident_id"]
    }), 201