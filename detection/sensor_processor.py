"""
RoadResQ - Sensor Processor

Processes accelerometer and gyroscope readings
before they are passed to the accident detector.
"""

import math
from detection.config import (
    MINIMUM_VALID_SAMPLES,
    MAXIMUM_ALLOWED_GAP_SECONDS
)


def calculate_acceleration_magnitude(x, y, z):
    """
    Calculate the total acceleration magnitude.
    """
    return math.sqrt(x**2 + y**2 + z**2)


def calculate_angular_velocity_magnitude(x, y, z):
    """
    Calculate the total angular velocity magnitude.
    """
    return math.sqrt(x**2 + y**2 + z**2)


def process_sensor_samples(samples):
    """
    Validate and process a batch of sensor readings.

    Expected input:
    [
        {
            "timestamp": 1766220000.0,
            "acceleration": {"x": 2.5, "y": 1.2, "z": 9.8},
            "gyroscope": {"x": 0.2, "y": 0.1, "z": 0.4}
        }
    ]
    """

    if not isinstance(samples, list):
        raise TypeError("Sensor samples must be provided as a list.")

    processed_samples = []
    invalid_samples = 0
    previous_timestamp = None
    large_gaps = 0

    for sample in samples:

        try:
            if not isinstance(sample, dict):
                raise ValueError("Invalid sample format.")

            timestamp = float(sample["timestamp"])

            acceleration = sample["acceleration"]
            gyroscope = sample["gyroscope"]

            ax = float(acceleration["x"])
            ay = float(acceleration["y"])
            az = float(acceleration["z"])

            gx = float(gyroscope["x"])
            gy = float(gyroscope["y"])
            gz = float(gyroscope["z"])

            values = [timestamp, ax, ay, az, gx, gy, gz]

            if not all(math.isfinite(value) for value in values):
                raise ValueError("Sensor readings contain invalid numbers.")

            if previous_timestamp is not None:

                time_difference = timestamp - previous_timestamp

                if time_difference <= 0:
                    raise ValueError("Timestamps must be increasing.")

                if time_difference > MAXIMUM_ALLOWED_GAP_SECONDS:
                    large_gaps += 1

            acceleration_magnitude = calculate_acceleration_magnitude(
                ax, ay, az
            )

            angular_velocity_magnitude = calculate_angular_velocity_magnitude(
                gx, gy, gz
            )

            processed_samples.append({
                "timestamp": timestamp,

                "acceleration": {
                    "x": ax,
                    "y": ay,
                    "z": az
                },

                "gyroscope": {
                    "x": gx,
                    "y": gy,
                    "z": gz
                },

                "acceleration_magnitude": acceleration_magnitude,
                "angular_velocity_magnitude": angular_velocity_magnitude
            })

            previous_timestamp = timestamp

        except (KeyError, TypeError, ValueError, OverflowError):
            invalid_samples += 1

    return {
        "processed_samples": processed_samples,
        "total_samples": len(samples),
        "valid_samples": len(processed_samples),
        "invalid_samples": invalid_samples,
        "large_gaps": large_gaps,
        "ready_for_detection": len(processed_samples) >= MINIMUM_VALID_SAMPLES
    }