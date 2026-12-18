"""Kiểm tra dữ liệu và kết quả của cả hai thuật toán mà không cần cài thêm thư viện giải TSP."""

import atexit
import hashlib
import importlib.util
import json
import math
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src.algorithms.backtracking import solve as solve_tsp_backtracking
from src.algorithms.bat_algorithm import solve as solve_tsp_bat
from src.core.data_loader import load_dataset, save_dataset, validate_distance_matrix


ROOT = Path(__file__).resolve().parents[1]
from experiments.report_fixtures import temporary_report_datasets

FIXTURES = temporary_report_datasets()
DATA = FIXTURES.__enter__()
atexit.register(FIXTURES.__exit__, None, None, None)
EXPECTED_KEYS = {"best_path", "best_cost", "exec_time", "history", "metrics"}


def sample_path(case_id):
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    return DATA / next(entry["files"]["json"]["path"] for entry in manifest if entry["case_id"] == case_id)


class TourTestCase(unittest.TestCase):
    def assert_tour(self, result, matrix, start=0):
        self.assertEqual(set(result), EXPECTED_KEYS)
        path = result["best_path"]
        self.assertEqual(len(path), len(matrix) + 1)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], start)
        self.assertEqual(sorted(path[:-1]), list(range(len(matrix))))
        cost = sum(matrix[origin][destination] for origin, destination in zip(path, path[1:]))
        self.assertAlmostEqual(result["best_cost"], cost)
        self.assertTrue(math.isfinite(result["best_cost"]))
        self.assertGreaterEqual(result["exec_time"], 0)


class DataTests(unittest.TestCase):
    def test_dataset_coverage_integrity_and_csv_equivalence(self):
        manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
        synthetic = [entry for entry in manifest if entry["distribution"] != "fixture"]
        expected = {(size, distribution, asymmetric) for size in (*range(5, 13), 15, 20, 30, 50, 60) for distribution in ("uniform", "clustered") for asymmetric in (False, True)}
        self.assertEqual({(entry["size"], entry["distribution"], entry["asymmetric"]) for entry in synthetic}, expected)
        self.assertEqual(len(manifest), 54)
        for entry in manifest:
            with self.subTest(case=entry["name"]):
                for file_info in entry["files"].values():
                    self.assertEqual(hashlib.sha256((DATA / file_info["path"]).read_bytes()).hexdigest(), file_info["sha256"])
                dataset = load_dataset(DATA / entry["files"]["json"]["path"])
                matrix = dataset["dist_matrix"]
                self.assertEqual(len(dataset["city_names"]), entry["size"])
                self.assertEqual(len(set(dataset["city_names"])), entry["size"])
                self.assertIn(dataset["units"], ("km", "km-equivalent"))
                self.assertEqual(matrix, load_dataset(DATA / entry["files"]["csv"]["path"])["dist_matrix"])
                self.assertEqual(len(matrix), entry["size"])
                self.assertTrue(all(matrix[city][city] == 0 for city in range(len(matrix))))
                symmetric = all(matrix[origin][destination] == matrix[destination][origin] for origin in range(len(matrix)) for destination in range(len(matrix)))
                self.assertEqual(symmetric, not entry["asymmetric"])

    def test_generator_is_reproducible(self):
        specification = importlib.util.spec_from_file_location("dataset_generator", ROOT / "experiments" / "report_fixtures" / "generate_datasets.py")
        generator = importlib.util.module_from_spec(specification)
        specification.loader.exec_module(generator)
        with tempfile.TemporaryDirectory() as temporary:
            output = Path(temporary)
            generator.generate_all(output)
            for generated in output.iterdir():
                self.assertEqual(generated.read_bytes(), (DATA / generated.name).read_bytes(), generated.name)

    def test_loading_roundtrip_coordinates_and_invalid_data(self):
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "case.json"
            path.write_text(json.dumps({"coords": [[0, 0], [3, 4]], "start_node": 1}), encoding="utf-8")
            dataset = load_dataset(path)
            self.assertEqual(dataset["dist_matrix"], [[0.0, 5.0], [5.0, 0.0]])
            save_dataset(path, dataset)
            self.assertEqual(load_dataset(path), dataset)
            for contents in ("{", '{"dist_matrix": [[0, 1], [1]]}', '{"dist_matrix": [[0, 1], [1, 0]], "start_node": 3}'):
                path.write_text(contents, encoding="utf-8")
                with self.assertRaises(ValueError):
                    load_dataset(path)
        for invalid in ([], [[0]], [[0, -1], [1, 0]], [[0, float("inf")], [1, 0]]):
            with self.assertRaises(ValueError):
                validate_distance_matrix(invalid)
        matrix = [[0, 1], [2, 0]]
        for solver in (solve_tsp_backtracking, solve_tsp_bat):
            with self.assertRaises(ValueError):
                solver(matrix, start_node=2)
        with self.assertRaises(ValueError):
            solve_tsp_bat(matrix, max_iter=0)


if __name__ == "__main__":
    unittest.main()
