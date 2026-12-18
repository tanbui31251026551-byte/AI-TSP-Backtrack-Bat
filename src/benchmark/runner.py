"""Chạy hai chế độ Backtracking và thử Bat với nhiều giá trị seed trên cùng một bộ dữ liệu để so sánh kết quả."""
import statistics
from pathlib import Path
from src.core.data_loader import load_dataset
from src.algorithms.backtracking import solve as solve_backtracking
from src.algorithms.bat_algorithm import solve as solve_bat

def run_case(path, repeats=5, timeout=1.0, node_limit=100000, n_bats=20, max_iter=100):
    if repeats < 1:
        raise ValueError("repeats must be positive")
    dataset = load_dataset(path)
    matrix = dataset["dist_matrix"]
    options = {"start_node": dataset["start_node"]}
    rows = []
    for pruning in (False, True):
        result = solve_backtracking(matrix, **options, use_pruning=pruning, timeout_s=timeout, node_limit=node_limit)
        rows.append({"algorithm": "backtrack_pruned" if pruning else "backtrack_plain", "seed": None, **result})
    exact = next((row["best_cost"] for row in rows if not row["metrics"]["stopped_early"]), None)
    for seed in range(repeats):
        rows.append({"algorithm": "discrete_bat", "seed": seed, **solve_bat(matrix, **options, seed=seed, n_bats=n_bats, max_iter=max_iter)})
    for row in rows:
        row.update(dataset=Path(path).name, size=len(matrix), exact_cost=exact)
        row["gap_percent"] = None if exact is None or exact == 0 else 100 * (row["best_cost"] - exact) / exact
        row["status"] = "heuristic" if row["algorithm"] == "discrete_bat" else "guarded" if row["metrics"]["stopped_early"] else "optimal"
    costs = [row["best_cost"] for row in rows if row["algorithm"] == "discrete_bat"]
    summary = {"dataset": Path(path).name, "size": len(matrix), "exact_cost": exact, "bat_runs": repeats, "bat_min_cost": min(costs), "bat_mean_cost": statistics.mean(costs), "bat_std_cost": statistics.pstdev(costs)}
    return rows, summary
