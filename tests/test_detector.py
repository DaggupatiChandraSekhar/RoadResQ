"""
RoadResQ - Accident Detection Tests

Tests the rule-based accident detection engine
using synthetic sensor readings.
"""

import csv
import unittest
from pathlib import Path

from detection.accident_detector import detect_accident


# Locate the sample dataset
BASE_DIR = Path(__file__).resolve().parent.parent
DATASET_PATH = BASE_DIR / "sample_data" / "sensor_samples.csv"


def load_sample_data():
    """Load and group sensor readings by scenario."""

    scenarios = {}

    with open(DATASET_PATH, "r", newline="") as file:
        reader = csv.DictReader(file)

        for row in reader:
            scenario = row["scenario"]

            sample = {
                "timestamp": float(row["timestamp"]),
                "acceleration": {
                    "x": float(row["accel_x"]),
                    "y": float(row["accel_y"]),
                    "z": float(row["accel_z"])
                },
                "gyroscope": {
                    "x": float(row["gyro_x"]),
                    "y": float(row["gyro_y"]),
                    "z": float(row["gyro_z"])
                }
            }

            scenarios.setdefault(scenario, []).append(sample)

    return scenarios


class TestAccidentDetection(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.scenarios = load_sample_data()

    def test_normal_riding(self):
        result = detect_accident(self.scenarios["normal_riding"])

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "LOW")

    def test_sudden_braking(self):
        result = detect_accident(self.scenarios["sudden_braking"])

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "LOW")

    def test_phone_drop(self):
        result = detect_accident(self.scenarios["phone_drop"])

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "MEDIUM")

    def test_pothole_impact(self):
        result = detect_accident(self.scenarios["pothole_impact"])

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "LOW")

    def test_simulated_impact(self):
        result = detect_accident(self.scenarios["simulated_impact"])

        self.assertTrue(result["potential_accident"])
        self.assertEqual(result["risk_level"], "HIGH")

    def test_post_impact_rotation(self):
        result = detect_accident(
            self.scenarios["post_impact_rotation"]
        )

        self.assertTrue(result["potential_accident"])
        self.assertEqual(result["risk_level"], "HIGH")

    def test_insufficient_data(self):
        result = detect_accident([])

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "INSUFFICIENT_DATA")

    def test_invalid_sensor_data(self):
        samples = [
            {"timestamp": 1000.0},
            {"timestamp": 1000.1},
            {"timestamp": 1000.2}
        ]

        result = detect_accident(samples)

        self.assertFalse(result["potential_accident"])
        self.assertEqual(result["risk_level"], "INSUFFICIENT_DATA")
    def test_single_unusual_reading(self):

        normal = self.scenarios["normal_riding"]

        unusual = {
            "timestamp": 1000.6,
            "acceleration": {
                "x": 25.0,
                "y": 18.0,
                "z": 20.0
            },
            "gyroscope": {
                "x": 4.0,
                "y": 3.0,
                "z": 2.5
            }
        }

        samples = normal[:5] + [unusual]

        result = detect_accident(samples)

        self.assertFalse(result["potential_accident"])

    def test_separated_unusual_readings(self):

        normal = self.scenarios["normal_riding"]

        unusual = {
            "timestamp": 8000.0,
            "acceleration": {"x": 25.0, "y": 18.0, "z": 20.0},
            "gyroscope": {"x": 4.0, "y": 3.0, "z": 2.5}
        }

        samples = [
            normal[0],
            normal[1],
            unusual,
            normal[2],
            unusual,
            normal[3]
        ]

        result = detect_accident(samples)

        self.assertFalse(result["potential_accident"])


if __name__ == "__main__":
    unittest.main(verbosity=2)