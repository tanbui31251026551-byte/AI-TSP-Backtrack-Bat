"""Giải TSP bằng hai cách: quay lui thuần và quay lui có cắt nhánh."""

from __future__ import annotations
from typing import Sequence

from src.utils.timer import Timer
from .backtracking_setup import prepare_search
from .backtracking_visit import visit


class SearchState:
    """Theo dõi giới hạn tìm kiếm và tuyến tốt nhất trong một lần chạy."""

    def __init__(self, matrix, start_node, best_path, best_cost, use_pruning, timeout_s, node_limit):
        self.matrix = matrix
        self.start_node = start_node
        self.best_path = best_path
        self.best_cost = best_cost
        self.history = [best_cost]
        self.use_pruning = use_pruning
        self.timeout_s = timeout_s
        self.node_limit = node_limit
        self.timer = Timer()
        self.nodes_visited = 0
        self.branches_pruned = 0
        self.stop_reason = None

    def guard_hit(self):
        if self.timeout_s is not None and self.timer.elapsed() >= self.timeout_s:
            self.stop_reason = 'timeout'
            return True
        if self.node_limit is not None and self.nodes_visited >= self.node_limit:
            self.stop_reason = 'node_limit'
            return True
        return False

    def close_tour(self, path, cost_so_far):
        total = cost_so_far + self.matrix[path[-1]][self.start_node]
        if total < self.best_cost:
            self.best_cost = total
            self.best_path = path + [self.start_node]
            self.history.append(total)


def solve(
    dist_matrix: Sequence[Sequence[float]],
    *,
    start_node: int = 0,
    use_pruning: bool = False,
    timeout_s: float | None = None,
    node_limit: int | None = None,
) -> dict[str, object]:
    """Tìm chu trình có chi phí thấp nhất bằng quay lui thuần hoặc quay lui có cắt nhánh.

    Hàm tạo sẵn một tuyến bằng cách thăm các thành phố còn lại theo thứ tự
    chỉ số rồi quay về điểm xuất phát. Nếu hết thời gian hoặc chạm giới hạn
    số nút, hàm vẫn trả về tuyến tốt nhất đã tìm được. Khi đó, chưa thể kết luận
    tuyến này là tối ưu.

    Để tính cận dưới, hàm xét đỉnh hiện tại và từng đỉnh chưa thăm. Với mỗi
    đỉnh, hàm cộng chi phí của cung đi ra rẻ nhất vào chi phí đã đi. Cách tính
    này vẫn áp dụng được khi chi phí đi và về khác nhau.
    """
    matrix, all_nodes, best_path, best_cost = prepare_search(dist_matrix, start_node, timeout_s, node_limit)
    search = SearchState(matrix, start_node, best_path, best_cost, use_pruning, timeout_s, node_limit)
    visit(search, [start_node], all_nodes - {start_node}, 0.0)
    return {
        'best_path': search.best_path,
        'best_cost': float(search.best_cost),
        'exec_time': search.timer.elapsed(),
        'history': search.history,
        'metrics': {
            'algorithm': 'backtracking',
            'use_pruning': use_pruning,
            'nodes_visited': search.nodes_visited,
            'branches_pruned': search.branches_pruned,
            'stopped_early': search.stop_reason is not None,
            'stop_reason': search.stop_reason,
        },
    }


def backtracking_tsp(*args, **kwargs) -> dict[str, object]:
    """Gọi :func:`solve` qua tên cũ ``backtracking_tsp`` để các chương trình trước đây vẫn chạy được."""

    return solve(*args, **kwargs)
