"""Hai giao diện dùng chung các hàm đọc dữ liệu, chạy thuật toán và tính độ lệch chi phí (Gap)."""

from __future__ import annotations

import math
from dataclasses import dataclass, fields
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]

from src.algorithms.backtracking import solve as solve_tsp_backtracking
from src.algorithms.bat_algorithm import solve as solve_tsp_bat
from src.core.data_loader import distance_matrix_from_coords, load_dataset

DATA_DIR = ROOT / "data"

@dataclass
class SolveRequest:
    coords: list[list[float]] | None = None
    dist_matrix: list[list[float]] | None = None
    start_node: int = 0
    algorithm: str = "all"
    timeout_s: float = 0.25
    node_limit: int = 20000
    n_bats: int = 20
    max_iter: int = 100
    f_min: float = 0.0
    f_max: float = 2.0
    alpha: float = 0.9
    gamma: float = 0.9
    loudness: float = 0.9
    pulse_rate: float = 0.1
    seed: int = 0

    def __post_init__(self):
        if self.coords is not None and not isinstance(self.coords, list):
            raise ValueError("coords must be a list of coordinate pairs")
        if self.dist_matrix is not None and not isinstance(self.dist_matrix, list):
            raise ValueError("dist_matrix must be a list of rows")
        if self.algorithm not in ("all", "backtrack_plain", "backtrack_pruned", "bat"):
            raise ValueError("Unknown algorithm")
        for name in ("start_node", "node_limit", "n_bats", "max_iter", "seed"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be an integer")
        for name in ("timeout_s", "f_min", "f_max", "alpha", "gamma", "loudness", "pulse_rate"):
            value = getattr(self, name)
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
                raise ValueError(f"{name} must be a finite number")

    @classmethod
    def from_payload(cls, payload):
        if not isinstance(payload, dict):
            raise ValueError("Request body must be a JSON object")
        names = {field.name for field in fields(cls)}
        return cls(**{name: value for name, value in payload.items() if name in names})


def synthesize_coords(n: int) -> list[list[float]]:
    if n <= 0:
        return []
    cx, cy, r = 300.0, 220.0, 160.0
    return [
        [round(cx + r * math.cos(2 * math.pi * i / n), 2), round(cy + r * math.sin(2 * math.pi * i / n), 2)]
        for i in range(n)
    ]


def list_datasets() -> dict[str, list[str]]:
    if not DATA_DIR.is_dir():
        return {"datasets": []}
    files = sorted(
        p.name
        for p in DATA_DIR.iterdir()
        if p.is_file()
        and p.suffix.lower() == ".json"
    )
    return {"datasets": files}


def get_dataset(name: str) -> dict[str, Any]:
    target = (DATA_DIR / name).resolve()
    if target.parent != DATA_DIR.resolve() or not target.is_file():
        raise FileNotFoundError(f"Dataset not found: {name}")
    ds = load_dataset(target)

    matrix = ds["dist_matrix"]
    coords = ds.get("coords") or synthesize_coords(len(matrix))
    return {
        "name": name,
        "coords": coords,
        "city_names": ds.get("city_names"),
        "dist_matrix": matrix,
        "start_node": ds.get("start_node", 0),
    }


def solve(req: SolveRequest, backtracking_solver=solve_tsp_backtracking, bat_solver=solve_tsp_bat) -> dict[str, Any]:
    if req.dist_matrix is not None:
        matrix = req.dist_matrix
    elif req.coords is not None:
        if len(req.coords) < 2:
            raise ValueError("Cần ít nhất 2 thành phố.")
        matrix = distance_matrix_from_coords(req.coords)
    else:
        raise ValueError("Cần cung cấp coords hoặc dist_matrix.")

    results: dict[str, Any] = {}
    safe_timeout = min(max(req.timeout_s, 0.1), 7.5)
    try:
        if req.algorithm in {"all", "backtrack_plain"}:
            results["backtrack_plain"] = backtracking_solver(
                matrix,
                start_node=req.start_node,
                use_pruning=False,
                timeout_s=safe_timeout,
                node_limit=req.node_limit,
            )
        if req.algorithm in {"all", "backtrack_pruned"}:
            results["backtrack_pruned"] = backtracking_solver(
                matrix,
                start_node=req.start_node,
                use_pruning=True,
                timeout_s=safe_timeout,
                node_limit=req.node_limit,
            )
        if req.algorithm in {"all", "bat"}:
            results["bat"] = bat_solver(
                matrix,
                start_node=req.start_node,
                n_bats=req.n_bats,
                max_iter=req.max_iter,
                f_min=req.f_min,
                f_max=req.f_max,
                alpha=req.alpha,
                gamma=req.gamma,
                loudness=req.loudness,
                pulse_rate=req.pulse_rate,
                seed=req.seed,
            )
    except ValueError as exc:
        raise ValueError(str(exc)) from exc

    gap_percent = None
    exact_ref = next(
        (
            result
            for name, result in results.items()
            if name != "bat" and not result["metrics"]["stopped_early"]
        ),
        None,
    )
    if exact_ref is not None and "bat" in results:
        c_exact = exact_ref["best_cost"]
        c_bat = results["bat"]["best_cost"]
        if c_exact > 0:
            gap_percent = round(((c_bat - c_exact) / c_exact) * 100.0, 2)

    return {
        "n_cities": len(matrix),
        "dist_matrix": matrix,
        "gap_percent": gap_percent,
        "results": results,
    }
