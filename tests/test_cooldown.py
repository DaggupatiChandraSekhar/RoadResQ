import unittest
from unittest.mock import patch

from backend import services


class TestIncidentCooldown(unittest.TestCase):

    def setUp(self):
        services.session_cooldowns.clear()

        self.samples = [
            {
                "timestamp": 1000.0,
                "acceleration": {"x": 25, "y": 18, "z": 20},
                "gyroscope": {"x": 4, "y": 3, "z": 2.5}
            }
        ]

        self.confirmation_data = {
            "session_id": "session_1",
            "severity": "HIGH",
            "latitude": 17.385,
            "longitude": 78.486,
            "timestamp": 1000.0,
            "reason": "Test accident detected.",
            "indicators_detected": ["HIGH_ACCELERATION"],
            "sensor_summary": {}
        }

        self.detection_result = {
            "potential_accident": True,
            "risk_level": "HIGH",
            "reason": "Test accident detected.",
            "indicators_detected": ["HIGH_ACCELERATION"],
            "sensor_summary": {}
        }

    # Detection must not immediately create an incident
    @patch("backend.services.create_incident")
    @patch("backend.services.detect_accident")
    def test_detection_does_not_create_incident(
        self, mock_detect, mock_create
    ):

        mock_detect.return_value = self.detection_result.copy()

        result = services.process_sensor_batch(
            self.samples,
            session_id="session_1"
        )

        self.assertTrue(result["potential_accident"])
        mock_create.assert_not_called()

    # First confirmed accident should create an incident
    @patch("backend.services.create_incident", return_value=101)
    def test_first_confirmation_creates_incident(self, mock_create):

        result, status_code = services.confirm_accident(
            self.confirmation_data
        )

        self.assertEqual(status_code, 201)
        self.assertTrue(result["incident_created"])
        self.assertEqual(result["incident_id"], 101)

        mock_create.assert_called_once()

    # Repeated confirmation within cooldown must be suppressed
    @patch("backend.services.create_incident", return_value=101)
    def test_duplicate_confirmation_is_suppressed(self, mock_create):

        services.confirm_accident(self.confirmation_data)

        result, status_code = services.confirm_accident(
            self.confirmation_data
        )

        self.assertEqual(status_code, 200)
        self.assertTrue(result["duplicate_suppressed"])

        mock_create.assert_called_once()

    # Different sessions should have independent cooldowns
    @patch("backend.services.create_incident", return_value=101)
    def test_different_sessions_are_independent(self, mock_create):

        services.confirm_accident(self.confirmation_data)

        second_session = self.confirmation_data.copy()
        second_session["session_id"] = "session_2"

        result, status_code = services.confirm_accident(
            second_session
        )

        self.assertEqual(status_code, 201)
        self.assertTrue(result["incident_created"])

        self.assertEqual(mock_create.call_count, 2)

    # Missing session ID must prevent registration
    @patch("backend.services.create_incident")
    def test_missing_session_id_rejected(self, mock_create):

        invalid_data = self.confirmation_data.copy()
        invalid_data["session_id"] = None

        result, status_code = services.confirm_accident(invalid_data)

        self.assertEqual(status_code, 400)
        self.assertFalse(result["incident_created"])

        mock_create.assert_not_called()


if __name__ == "__main__":
    unittest.main(verbosity=2)