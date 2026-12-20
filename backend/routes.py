
from flask import Blueprint, request, jsonify

from backend.services import (
    register_incident,
    fetch_incidents,
    change_incident_status,
    process_sensor_batch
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

    result = process_sensor_batch(samples)
    return jsonify(result), 200


# Register Incident
@api.route("/api/incidents", methods=["POST"])
def create_incident_route():
    data = request.get_json(silent=True)

    if not data or "severity" not in data or "timestamp" not in data:
        return jsonify({"error": "Missing required fields"}), 400

    result = register_incident(data)
    return jsonify(result), 201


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
