"""Kiểm tra mô hình TSP, cách chọn điểm xuất phát và bộ đo thời gian."""
import unittest
from unittest.mock import patch

from src.core.tsp_problem import TSPProblem
from src.utils.timer import Timer


class StructureTests(unittest.TestCase):
    def test_problem_copies_input_and_computes_closed_cost(self):
        matrix = [[0, 3], [7, 0]]
        problem = TSPProblem.from_dataset({'dist_matrix': matrix, 'start_node': 1})
        matrix[0][1] = 100
        self.assertEqual(problem.cost([1, 0, 1]), 10)

    def test_timer_uses_elapsed_interval(self):
        with patch('src.utils.timer.perf_counter', side_effect=[10, 12.5]):
            timer = Timer()
            self.assertEqual(timer.elapsed(), 2.5)

    def test_problem_rejects_invalid_start(self):
        for start in (True, -1, 2):
            with self.subTest(start=start), self.assertRaises(ValueError):
                TSPProblem([[0, 1], [1, 0]], start)
