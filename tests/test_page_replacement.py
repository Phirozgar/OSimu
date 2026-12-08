import unittest

from algorithms.page_replacement import page_replacement


class PageReplacementTests(unittest.TestCase):
    def setUp(self):
        self.references = [1, 2, 3, 1, 4, 2]

    def test_fifo_worked_example(self):
        result = page_replacement(self.references, 3, "fifo")
        self.assertEqual(result["total_faults"], 4)
        self.assertEqual(result["total_hits"], 2)
        self.assertEqual(result["fault_rate"], 66.67)
        self.assertEqual(result["events"][5]["frames"], [4, 2, 3])
        self.assertEqual(result["events"][5]["evicted_page"], 1)

    def test_fifo_hit_does_not_change_queue(self):
        result = page_replacement([1, 2, 1, 3], 2, "fifo")
        hit = result["events"][3]
        self.assertEqual(hit["result"], "HIT")
        self.assertEqual(hit["fifo_queue"], [1, 2])

    def test_lru_hit_updates_recency(self):
        result = page_replacement([1, 2, 1, 3], 2, "lru")
        self.assertEqual(result["events"][3]["lru_recency"], {1: 3, 2: 2})

    def test_validation(self):
        with self.assertRaises(ValueError):
            page_replacement([], 3, "fifo")
        with self.assertRaises(ValueError):
            page_replacement([1, 2], 0, "lru")


if __name__ == "__main__":
    unittest.main()
