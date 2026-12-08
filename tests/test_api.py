import unittest

from app import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        app.config["TESTING"] = True
        self.client = app.test_client()

    def test_scheduling_api(self):
        response = self.client.post("/api/scheduling", json={
            "algorithm": "round_robin",
            "processes": [
                {"id": "P1", "arrival_time": 0, "burst_time": 5},
                {"id": "P2", "arrival_time": 1, "burst_time": 3},
                {"id": "P3", "arrival_time": 2, "burst_time": 1},
            ],
            "quantum": 2,
        })
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.get_json()["gantt_chart"]), 6)

    def test_validation_api(self):
        response = self.client.post("/api/page-replacement", json={
            "algorithm": "fifo", "reference_string": [], "frame_count": 3,
        })
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())


if __name__ == "__main__":
    unittest.main()
