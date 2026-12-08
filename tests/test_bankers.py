import unittest

from algorithms.bankers import bankers_safety


class BankersTests(unittest.TestCase):
    def test_worked_example_is_safe(self):
        result = bankers_safety(
            [3, 3, 2],
            [[0, 1, 0], [2, 0, 0], [3, 0, 2], [2, 1, 1], [0, 0, 2]],
            [[7, 5, 3], [3, 2, 2], [9, 0, 2], [2, 2, 2], [4, 3, 3]],
        )
        self.assertTrue(result["is_safe"])
        self.assertEqual(set(result["safe_sequence"]), {"P0", "P1", "P2", "P3", "P4"})
        self.assertEqual(result["safe_sequence"][0], "P1")
        self.assertEqual(result["safe_sequence"][1], "P3")
        self.assertEqual(result["need"][0], [7, 4, 3])

    def test_unsafe_state(self):
        result = bankers_safety(
            [0, 0],
            [[0, 1], [1, 0]],
            [[2, 1], [1, 2]],
        )
        self.assertFalse(result["is_safe"])
        self.assertEqual(result["safe_sequence"], [])

    def test_invalid_dimensions_and_allocation(self):
        with self.assertRaises(ValueError):
            bankers_safety([3, 2], [[1]], [[2]])
        with self.assertRaises(ValueError):
            bankers_safety([3, 2], [[4, 0]], [[3, 2]])


if __name__ == "__main__":
    unittest.main()
