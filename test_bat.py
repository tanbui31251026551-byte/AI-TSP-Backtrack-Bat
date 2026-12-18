"""Kiểm tra kết quả của thuật toán Bat."""

import unittest
from src.algorithms.bat_algorithm import solve as solve_tsp_bat
from src.core.data_loader import load_dataset
from test_phase2 import TourTestCase, sample_path


class BatTests(TourTestCase):
    def test_bat_reproducibility_and_history_on_large_cases(self):
        for size in (5, 12, 15, 20, 30, 50, 60):
            for direction in ("symmetric", "asymmetric"):
                with self.subTest(size=size, direction=direction):
                    matrix = load_dataset(sample_path(f"n{size:02d}_uniform_{direction}"))["dist_matrix"]
                    first = solve_tsp_bat(matrix, seed=42, n_bats=8, max_iter=15)
                    second = solve_tsp_bat(matrix, seed=42, n_bats=8, max_iter=15)
                    self.assert_tour(first, matrix)
                    self.assertEqual(first["best_path"], second["best_path"])
                    self.assertEqual(first["history"], second["history"])
                    self.assertEqual(len(first["history"]), 15)
                    self.assertEqual(first["history"][-1], first["best_cost"])
                    self.assertTrue(all(later <= earlier for earlier, later in zip(first["history"], first["history"][1:])))


if __name__ == "__main__":
    unittest.main()
