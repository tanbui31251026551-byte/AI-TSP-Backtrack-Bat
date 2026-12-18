"""Kiểm tra dữ liệu và chọn tuyến đầu tiên để có chi phí so sánh khi quay lui."""

import math

from src.core.distance_matrix import validate_distance_matrix
from src.core.tsp_problem import tour_cost


def _validate_options(matrix: list[list[float]], start_node: int, timeout_s: float | None, node_limit: int | None) -> None:
    if isinstance(start_node, bool) or not isinstance(start_node, int):
        raise ValueError("start_node must be an integer")
    if not 0 <= start_node < len(matrix):
        raise ValueError(f"start_node must be in [0, {len(matrix) - 1}]")
    if timeout_s is not None and (not isinstance(timeout_s, (int, float)) or not math.isfinite(timeout_s) or timeout_s <= 0):
        raise ValueError("timeout_s must be a finite positive number")
    if node_limit is not None and (isinstance(node_limit, bool) or not isinstance(node_limit, int) or node_limit <= 0):
        raise ValueError("node_limit must be a positive integer")


def prepare_search(dist_matrix, start_node, timeout_s, node_limit):
    matrix = validate_distance_matrix(dist_matrix)
    _validate_options(matrix, start_node, timeout_s, node_limit)
    n = len(matrix)
    all_nodes = set(range(n))

    best_path = [start_node, *sorted(all_nodes - {start_node}), start_node]
    best_cost = tour_cost(matrix, best_path)
    return matrix, all_nodes, best_path, best_cost
