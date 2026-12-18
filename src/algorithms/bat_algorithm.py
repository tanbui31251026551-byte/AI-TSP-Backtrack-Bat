"""Giải TSP bằng thuật toán Bat rời rạc. Mỗi cá thể biểu diễn một thứ tự ghé thăm các thành phố."""

from __future__ import annotations

import random
from src.utils.timer import Timer
from typing import Sequence

from src.core.distance_matrix import validate_distance_matrix
from src.core.tsp_problem import tour_cost
from .bat_fitness import _validate_parameters, fitness
from .bat_motion import _swap_move, update_position, update_signals, update_velocity
from .bat_local_search import local_search


def initialize_population(remaining, n_bats, matrix, start_node, rng):
    """Dùng ``rng`` để xáo trộn thứ tự các thành phố cho từng cá thể rồi tính chi phí mỗi tuyến."""
    bats, costs = [], []
    for _ in range(n_bats):
        route = remaining[:]
        rng.shuffle(route)
        bats.append(route)
        costs.append(fitness(matrix, start_node, route))
    return bats, costs


improve_locally = local_search


def solve(
    dist_matrix: Sequence[Sequence[float]],
    *,
    start_node: int = 0,
    n_bats: int = 20,
    max_iter: int = 100,
    f_min: float = 0.0,
    f_max: float = 2.0,
    alpha: float = 0.9,
    gamma: float = 0.9,
    loudness: float = 0.9,
    pulse_rate: float = 0.1,
    local_search: bool = True,
    seed: int | None = None,
) -> dict[str, object]:
    """Tìm tuyến bằng thuật toán Bat rời rạc.

    Để lặp lại quá trình tìm kiếm, dùng cùng dữ liệu, cùng tham số và cùng
    một giá trị ``seed`` cụ thể.
    """

    matrix = validate_distance_matrix(dist_matrix)
    n = len(matrix)
    if isinstance(start_node, bool) or not isinstance(start_node, int) or not 0 <= start_node < n:
        raise ValueError(f"start_node must be an integer in [0, {n - 1}]")
    _validate_parameters(n_bats, max_iter, f_min, f_max, alpha, gamma, loudness, pulse_rate)
    rng = random.Random(seed)
    remaining = [node for node in range(n) if node != start_node]
    timer = Timer()

    bats, costs = initialize_population(remaining, n_bats, matrix, start_node, rng)
    best_index = min(range(n_bats), key=lambda index: costs[index])
    best_route = bats[best_index][:]
    best_cost = costs[best_index]
    initial_loudness = loudness
    initial_pulse = pulse_rate
    histories: list[float] = []
    final_frequencies: list[float] = []

    for iteration in range(max_iter):
        for index, route in enumerate(bats):
            frequency = f_min + (f_max - f_min) * rng.random()
            final_frequencies.append(frequency)
            intensity = update_velocity(frequency, n)
            candidate = update_position(route, best_route, rng, intensity, pulse_rate)
            if rng.random() < 0.35:
                candidate = _swap_move(candidate, rng)
            if local_search and rng.random() < 0.5:
                candidate = improve_locally(candidate, matrix, start_node, rng)
            candidate_cost = fitness(matrix, start_node, candidate)
            if candidate_cost <= costs[index] or rng.random() < loudness:
                bats[index] = candidate
                costs[index] = candidate_cost
                if candidate_cost < best_cost:
                    best_route = candidate[:]
                    best_cost = candidate_cost
                    loudness, pulse_rate = update_signals(loudness, alpha, initial_pulse, gamma, iteration)
        histories.append(float(best_cost))

    best_path = [start_node, *best_route, start_node]
    elapsed = timer.elapsed()
    return {
        "best_path": best_path,
        "best_cost": float(tour_cost(matrix, best_path)),
        "exec_time": elapsed,
        "history": histories,
        "metrics": {
            "algorithm": "discrete_bat",
            "n_bats": n_bats,
            "iterations": max_iter,
            "seed": seed,
            "local_search": local_search,
            "initial_loudness": initial_loudness,
            "final_loudness": loudness,
            "initial_pulse_rate": initial_pulse,
            "final_pulse_rate": pulse_rate,
            "last_frequency": final_frequencies[-1] if final_frequencies else None,
        },
    }


def bat_algorithm_tsp(*args, **kwargs) -> dict[str, object]:
    """Gọi :func:`solve` qua tên cũ ``bat_algorithm_tsp`` để các chương trình trước đây vẫn chạy được."""

    return solve(*args, **kwargs)
