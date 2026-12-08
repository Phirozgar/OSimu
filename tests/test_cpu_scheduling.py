import unittest

from algorithms.cpu_scheduling import fcfs, round_robin, sjf, validate_processes


class CpuSchedulingTests(unittest.TestCase):
    def setUp(self):
        self.processes = [
            {"id": "P1", "arrival_time": 0, "burst_time": 5},
            {"id": "P2", "arrival_time": 1, "burst_time": 3},
            {"id": "P3", "arrival_time": 2, "burst_time": 1},
        ]

    def test_fcfs_example(self):
        result = fcfs(self.processes)
        metrics = {row["id"]: row for row in result["process_metrics"]}
        self.assertEqual(metrics["P1"]["completion_time"], 5)
        self.assertEqual(metrics["P2"]["completion_time"], 8)
        self.assertEqual(metrics["P3"]["completion_time"], 9)
        self.assertEqual(sum(s["end"] - s["start"] for s in result["gantt_chart"] if s["process"] != "IDLE"), 9)

    def test_fcfs_initial_idle(self):
        result = fcfs([{"id": "P1", "arrival_time": 4, "burst_time": 2}])
        self.assertEqual(result["gantt_chart"][0], {"process": "IDLE", "start": 0, "end": 4})

    def test_sjf_uses_ready_shortest_job(self):
        result = sjf([
            {"id": "P1", "arrival_time": 0, "burst_time": 7},
            {"id": "P2", "arrival_time": 2, "burst_time": 4},
            {"id": "P3", "arrival_time": 2, "burst_time": 1},
        ])
        execution = [s["process"] for s in result["gantt_chart"] if s["process"] != "IDLE"]
        self.assertEqual(execution, ["P1", "P3", "P2"])

    def test_round_robin_worked_example(self):
        result = round_robin(self.processes, 2)
        self.assertEqual(
            [(s["process"], s["start"], s["end"]) for s in result["gantt_chart"]],
            [("P1", 0, 2), ("P2", 2, 4), ("P3", 4, 5), ("P1", 5, 7), ("P2", 7, 8), ("P1", 8, 9)],
        )
        metrics = {row["id"]: row for row in result["process_metrics"]}
        self.assertEqual(metrics["P1"], {"id": "P1", "arrival_time": 0, "burst_time": 5, "completion_time": 9, "turnaround_time": 9, "waiting_time": 4, "response_time": 0})
        self.assertEqual(metrics["P3"]["response_time"], 2)

    def test_round_robin_arrival_at_quantum_boundary(self):
        result = round_robin([
            {"id": "P1", "arrival_time": 0, "burst_time": 2},
            {"id": "P2", "arrival_time": 2, "burst_time": 1},
        ], 2)
        self.assertEqual(result["gantt_chart"][1]["process"], "P2")

    def test_validation(self):
        with self.assertRaises(ValueError):
            validate_processes([{"id": "P1", "arrival_time": -1, "burst_time": 2}])
        with self.assertRaises(ValueError):
            validate_processes([{"id": "P1", "arrival_time": 0, "burst_time": 2}, {"id": "P1", "arrival_time": 1, "burst_time": 2}])


if __name__ == "__main__":
    unittest.main()
