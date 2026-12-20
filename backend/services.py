import time
import threading

from backend.models import (
    create_incident,
    get_all_incidents,
    update_incident_status
)

try:
    from detection.accident_detector import detect_accident
except ImportError:
    detect_accident = None


# =====================================
# ACCIDENT DETECTION CONFIGURATION
# =====================================

DETECTION_COOLDOWN_SECONDS = 30

session_cooldowns = {}
cooldown_lock = threading.Lock()


# =====================================
# PROCESS SENSOR DATA
# =====================================

def process_sensor_batch(
    samples,
    latitude=None,
    longitude=None,
    session_id=None
):
    """
    Analyse sensor readings.

    IMPORTANT:
    This function only detects potential accidents.
    It does NOT create incidents.
    Incident registration happens after countdown confirmation.
    """

    if detect_accident is None:
        return {
            "error": "Accident detection module is not integrated yet"
        }

    result = detect_accident(samples)

    return result


# =====================================
# CONFIRM ACCIDENT AFTER COUNTDOWN
# =====================================

def confirm_accident(data):

    session_id = data.get("session_id")

    if not session_id:
        return {
            "error": "Session ID is required",
            "incident_created": False
        }, 400

    current_time = time.monotonic()

    # Check duplicate incident cooldown
    with cooldown_lock:

        previous_detection = session_cooldowns.get(session_id)

        if (
            previous_detection is not None
            and current_time - previous_detection
            < DETECTION_COOLDOWN_SECONDS
        ):
            return {
                "incident_created": False,
                "duplicate_suppressed": True,
                "message": "Duplicate incident suppressed."
            }, 200

        # Reserve this session before creating the incident
        session_cooldowns[session_id] = current_time

    try:

        incident_id = create_incident(
            sensor_id="mobile_sensor",
            severity=data.get("severity", "HIGH"),
            latitude=data.get("latitude"),
            longitude=data.get("longitude"),
            impact_force=None,
            vehicle_speed=None,
            timestamp=data.get("timestamp"),
            reason=data.get("reason"),
            indicators_detected=data.get(
                "indicators_detected", []
            ),
            sensor_summary=data.get(
                "sensor_summary", {}
            )
        )

        return {
            "incident_created": True,
            "duplicate_suppressed": False,
            "incident_id": incident_id,
            "message": "Accident incident registered successfully."
        }, 201

    except Exception:

        # Allow retry if database registration fails
        with cooldown_lock:
            session_cooldowns.pop(session_id, None)

        raise


# =====================================
# MANUAL INCIDENT REGISTRATION
# =====================================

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
        indicators_detected=data.get(
            "indicators_detected", []
        ),
        sensor_summary=data.get(
            "sensor_summary", {}
        )
    )

    return {
        "incident_id": incident_id,
        "message": "Incident registered successfully"
    }


# =====================================
# FETCH INCIDENTS
# =====================================

def fetch_incidents():
    return get_all_incidents()


# =====================================
# UPDATE INCIDENT STATUS
# =====================================

def change_incident_status(incident_id, status):

    update_incident_status(incident_id, status)

    return {
        "message": "Incident status updated successfully"
    }