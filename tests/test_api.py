import unittest
from unittest.mock import patch

from app import app
from backend import services


class TestRoadResQAPI(unittest.TestCase):

    def setUp(self):
        self.client = app.test_client()
        services.session_cooldowns.clear()

        self.confirmation_data = {
            "session_id": "api_test_session",
            "severity": "HIGH",
            "latitude": 17.385,
            "longitude": 78.486,
            "timestamp": 1000.0,
            "reason": "Test accident detected.",
            "indicators_detected": ["HIGH_ACCELERATION"],
            "sensor_summary": {}
        }

    def test_health_check(self):

        response = self.client.get("/api/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json["status"], "online")

    @patch(
        "backend.routes.process_sensor_batch",
        return_value={
            "potential_accident": True,
            "risk_level": "HIGH"
        }
    )
    def test_sensor_batch_detection(self, mock_process):

        response = self.client.post(
            "/api/sensors/batch",
            json={
                "session_id": "test_session",
                "samples": [{
                    "timestamp": 1000,
                    "acceleration": {"x": 1, "y": 2, "z": 3},
                    "gyroscope": {"x": 1, "y": 2, "z": 3}
                }]
            }
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["potential_accident"])

    @patch(
        "backend.services.create_incident",
        return_value=201
    )
    def test_accident_confirmation(self, mock_create):

        response = self.client.post(
            "/api/incidents/confirm",
            json=self.confirmation_data
        )

        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json["incident_created"])

    def test_confirmation_without_session_id(self):

        data = self.confirmation_data.copy()
        data["session_id"] = None

        response = self.client.post(
            "/api/incidents/confirm",
            json=data
        )

        self.assertEqual(response.status_code, 400)

    @patch(
        "backend.services.create_incident",
        return_value=201
    )
    def test_duplicate_confirmation(self, mock_create):

        self.client.post(
            "/api/incidents/confirm",
            json=self.confirmation_data
        )

        response = self.client.post(
            "/api/incidents/confirm",
            json=self.confirmation_data
        )

        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json["duplicate_suppressed"])

        mock_create.assert_called_once()

    @patch(
        "backend.services.register_incident",
        return_value={"incident_id": 301}
    )
    def test_manual_emergency_alert(self, mock_register):

        response = self.client.post(
            "/api/alerts",
            json={
                "location": {
                    "latitude": 17.385,
                    "longitude": 78.486
                },
                "timestamp_ms": 1000000
            }
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json["incident_id"], 301)


if __name__ == "__main__":
    unittest.main(verbosity=2)