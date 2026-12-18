"""Kiểm tra kết quả của thuật toán Backtracking."""

import json
import unittest
from unittest.mock import patch
from src.algorithms.backtracking import solve as solve_tsp_backtracking
from src.core.data_loader import load_dataset
from test_phase2 import TourTestCase, sample_path


class BacktrackingTests(TourTestCase):
    def test_known_optimum_and_nonzero_start(self):
        for direction in ("symmetric", "asymmetric"):
            matrix = load_dataset(sample_path(f"fixture_n05_ring_{direction}"))["dist_matrix"]
            for start in (0, 3):
                results = [solve_tsp_backtracking(matrix, start_node=start, use_pruning=pruning) for pruning in (False, True)]
                for result in results:
                    self.assert_tour(result, matrix, start)
                    fixture = json.loads(sample_path(f"fixture_n05_ring_{direction}").read_text(encoding="utf-8"))
                    self.assertAlmostEqual(result["best_cost"], fixture["metadata"]["known_optimal_cost"])
                    self.assertFalse(result["metrics"]["stopped_early"])
                self.assertGreater(results[1]["metrics"]["branches_pruned"], 0)
                self.assertLessEqual(results[1]["metrics"]["nodes_visited"], results[0]["metrics"]["nodes_visited"])

    def test_small_generated_exact_agreement(self):
        for size in (5, 6, 7, 8):
            for distribution in ("uniform", "clustered"):
                for direction in ("symmetric", "asymmetric"):
                    with self.subTest(size=size, distribution=distribution, direction=direction):
                        matrix = load_dataset(sample_path(f"n{size:02d}_{distribution}_{direction}"))["dist_matrix"]
                        plain = solve_tsp_backtracking(matrix)
                        pruned = solve_tsp_backtracking(matrix, use_pruning=True)
                        self.assert_tour(plain, matrix)
                        self.assert_tour(pruned, matrix)
                        self.assertAlmostEqual(plain["best_cost"], pruned["best_cost"])

    def test_large_case_guards(self):
        matrix = load_dataset(sample_path("n60_clustered_asymmetric"))["dist_matrix"]
        for pruning in (False, True):
            limited = solve_tsp_backtracking(matrix, node_limit=3, use_pruning=pruning)
            self.assert_tour(limited, matrix)
            self.assertEqual(limited["metrics"]["stop_reason"], "node_limit")
            self.assertLessEqual(limited["metrics"]["nodes_visited"], 3)
        with patch("src.utils.timer.perf_counter", side_effect=[0.0, 2.0, 2.0]):
            timed = solve_tsp_backtracking(matrix, timeout_s=1.0)
        self.assert_tour(timed, matrix)
        self.assertTrue(timed["metrics"]["stopped_early"])
        self.assertEqual(timed["metrics"]["stop_reason"], "timeout")


if __name__ == "__main__":
    unittest.main()
