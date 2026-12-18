"""Thử lần lượt các đỉnh chưa thăm, ưu tiên chặng có chi phí thấp hơn."""

from .backtracking_pruning import should_prune


def visit(search, path, remaining, cost_so_far):
    if search.stop_reason is not None or search.guard_hit():
        return
    search.nodes_visited += 1
    current = path[-1]
    if not remaining:
        search.close_tour(path, cost_so_far)
        return
    if should_prune(search, current, remaining, cost_so_far):
        return

    matrix = search.matrix
    candidates = sorted(remaining, key=lambda node: (matrix[current][node], node))
    for next_node in candidates:
        if search.guard_hit():
            return
        next_cost = cost_so_far + matrix[current][next_node]
        next_remaining = remaining - {next_node}
        if should_prune(search, next_node, next_remaining, next_cost):
            continue
        visit(search, path + [next_node], next_remaining, next_cost)
        if search.stop_reason is not None:
            return
