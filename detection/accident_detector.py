"""
RoadResQ - Improved Accident Detection Engine

Rule-based detection using:
1. High acceleration
2. High rotational movement
3. Consecutive unusual sensor events
"""

from detection.config import (
    ACCELERATION_THRESHOLD,
    ANGULAR_VELOCITY_THRESHOLD,
    MIN_CONSECUTIVE_EVENTS
)

from detection.sensor_processor import process_sensor_samples


def detect_accident(samples):

    result = process_sensor_samples(samples)

    if not result["ready_for_detection"]:
        return {
            "potential_accident": False,
            "risk_level": "INSUFFICIENT_DATA",
            "reason": "Not enough valid sensor readings.",
            "indicators_detected": [],
            "sensor_summary": {}
        }

    processed = result["processed_samples"]

    acceleration_values = [
        s["acceleration_magnitude"] for s in processed
    ]

    angular_values = [
        s["angular_velocity_magnitude"] for s in processed
    ]

    peak_acceleration = max(acceleration_values)
    peak_angular_velocity = max(angular_values)

    average_acceleration = (
        sum(acceleration_values) / len(acceleration_values)
    )

    average_angular_velocity = (
        sum(angular_values) / len(angular_values)
    )

    indicators = []

    if peak_acceleration >= ACCELERATION_THRESHOLD:
        indicators.append("HIGH_ACCELERATION")

    if peak_angular_velocity >= ANGULAR_VELOCITY_THRESHOLD:
        indicators.append("HIGH_ROTATIONAL_MOVEMENT")

    # Count consecutive readings containing both indicators.
    consecutive_events = 0
    maximum_consecutive_events = 0

    for sample in processed:

        high_acceleration = (
            sample["acceleration_magnitude"] >= ACCELERATION_THRESHOLD
        )

        high_rotation = (
            sample["angular_velocity_magnitude"] >= ANGULAR_VELOCITY_THRESHOLD
        )

        if high_acceleration and high_rotation:

            consecutive_events += 1

            maximum_consecutive_events = max(
                maximum_consecutive_events,
                consecutive_events
            )

        else:
            consecutive_events = 0

    # Accident-like event requires sustained combined movement.
    potential_accident = (
        maximum_consecutive_events >= MIN_CONSECUTIVE_EVENTS
    )

    if potential_accident:

        risk_level = "HIGH"

        reason = (
            "Consecutive high-acceleration and rotational "
            "movement events detected."
        )

    elif indicators:

        risk_level = "MEDIUM"

        reason = (
            "Unusual sensor movement detected. "
            "Further confirmation required."
        )

    else:

        risk_level = "LOW"

        reason = "No significant unusual movement detected."

    return {
        "potential_accident": potential_accident,
        "risk_level": risk_level,
        "reason": reason,
        "indicators_detected": indicators,

        "sensor_summary": {
            "peak_acceleration": round(peak_acceleration, 2),
            "average_acceleration": round(average_acceleration, 2),

            "peak_angular_velocity": round(peak_angular_velocity, 2),
            "average_angular_velocity": round(average_angular_velocity, 2),

            "maximum_consecutive_events": maximum_consecutive_events,

            "valid_samples": len(processed)
        }
    }