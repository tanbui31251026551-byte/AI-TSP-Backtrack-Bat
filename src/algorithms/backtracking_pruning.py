"""Tính cận dưới và bỏ qua những nhánh không thể rẻ hơn tuyến tốt nhất."""


def lower_bound(matrix, start_node, current: int, remaining: set[int], cost_so_far: float) -> float:
    if not remaining:
        return cost_so_far + matrix[current][start_node]
    targets = remaining | {start_node}
    bound = cost_so_far + min(matrix[current][node] for node in targets)
    for node in remaining:
        outgoing_targets = (remaining - {node}) | {start_node}
        bound += min(matrix[node][target] for target in outgoing_targets)
    return bound


def should_prune(search, current, remaining, cost_so_far):
    if not search.use_pruning:
        return False
    bound = lower_bound(search.matrix, search.start_node, current, remaining, cost_so_far)
    if bound >= search.best_cost:
        search.branches_pruned += 1
        return True
    return False
