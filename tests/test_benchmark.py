"""Kiểm tra cách chọn chi phí tối ưu làm mốc so sánh và các chỉ số tổng hợp sau mỗi đợt chạy."""
import unittest
import json
from pathlib import Path

from experiments.benchmark import run_case
from test_phase2 import sample_path

DATA = Path(__file__).resolve().parents[1] / "data"


class BenchmarkTests(unittest.TestCase):
    def test_completed_reference_and_stability(self):
        rows, summary = run_case(sample_path("fixture_n05_ring_asymmetric"), repeats=3, max_iter=10)
        self.assertEqual(len(rows), 5)
        expected = json.loads(sample_path("fixture_n05_ring_asymmetric").read_text(encoding="utf-8"))["metadata"]["known_optimal_cost"]
        self.assertAlmostEqual(summary["exact_cost"], expected)
        self.assertEqual(summary["bat_runs"], 3)
        self.assertGreaterEqual(summary["bat_std_cost"], 0)
        for row in rows:
            self.assertAlmostEqual(row["exact_cost"], expected)
            self.assertGreaterEqual(row["gap_percent"], 0)

    def test_guarded_reference_is_not_exact(self):
        rows, summary = run_case(sample_path("n20_clustered_asymmetric"), repeats=2, node_limit=1, max_iter=3)
        self.assertIsNone(summary["exact_cost"])
        self.assertTrue(all(row["gap_percent"] is None for row in rows))
        self.assertTrue(all(row["status"] == "guarded" for row in rows[:2]))

    def test_invalid_repeats(self):
        with self.assertRaises(ValueError):
            run_case(sample_path("fixture_n05_ring_symmetric"), repeats=0)
