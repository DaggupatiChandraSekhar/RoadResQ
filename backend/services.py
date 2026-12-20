
from backend.models import (
    create_incident,
    get_all_incidents,
    update_incident_status
)

try:
    from detection.accident_detector import detect_accident
except ImportError:
    detect_accident = None


# Process sensor batch using Emmanuel's detector
def process_sensor_batch(samples):
    if detect_accident is None:
        return {
            "error": "Accident detection module is not integrated yet"
        }

    result = detect_accident(samples)

    if result.get("potential_accident"):
        summary = result.get("sensor_summary", {})

        incident_id = create_incident(
            sensor_id="mobile_sensor",
            severity=result.get("risk_level", "UNKNOWN"),
            latitude=summary.get("latitude"),
            longitude=summary.get("longitude"),
            impact_force=summary.get("impact_force"),
            vehicle_speed=summary.get("vehicle_speed"),
            timestamp=samples[-1]["timestamp"],
            reason=result.get("reason"),
            indicators_detected=result.get("indicators_detected", []),
            sensor_summary=summary
        )

        result["incident_id"] = incident_id

    return result


# Register a manual incident
def register_incident(data):
    incident_id = create_incident(
        sensor_id=data.get("sensor_id", "mobile_sensor"),
        severity=data["severity"],
        latitude=data.get("latitude"),
        longitude=data.get("longitude"),
        impact_force=data.get("impact_force"),
        vehicle_speed=data.get("vehicle_speed"),
        timestamp=data["timestamp"],
        reason=data.get("reason"),
        indicators_detected=data.get("indicators_detected", []),
        sensor_summary=data.get("sensor_summary", {})
    )

    return {
        "incident_id": incident_id,
        "message": "Incident registered successfully"
    }


# Fetch all incidents
def fetch_incidents():
    return get_all_incidents()


# Update incident status
def change_incident_status(incident_id, status):
    update_incident_status(incident_id, status)

    return {
        "message": "Incident status updated successfully"
    }

