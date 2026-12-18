"""Kiểm tra tham số Bat và tính chi phí của một tuyến khép kín."""

from __future__ import annotations

import math

from src.core.tsp_problem import tour_cost


def _validate_parameters(
    n_bats: int,
    max_iter: int,
    f_min: float,
    f_max: float,
    alpha: float,
    gamma: float,
    loudness: float,
    pulse_rate: float,
) -> None:
    if isinstance(n_bats, bool) or not isinstance(n_bats, int) or n_bats < 1:
        raise ValueError("n_bats must be a positive integer")
    if isinstance(max_iter, bool) or not isinstance(max_iter, int) or max_iter < 1:
        raise ValueError("max_iter must be a positive integer")
    values = {"f_min": f_min, "f_max": f_max, "alpha": alpha, "gamma": gamma, "loudness": loudness, "pulse_rate": pulse_rate}
    if any(not isinstance(value, (int, float)) or not math.isfinite(value) for value in values.values()):
        raise ValueError("Bat parameters must be finite numbers")
    if f_min < 0 or f_max < f_min:
        raise ValueError("require 0 <= f_min <= f_max")
    if not 0 < alpha <= 1 or gamma < 0 or not 0 <= loudness <= 1 or not 0 <= pulse_rate <= 1:
        raise ValueError("alpha, gamma, loudness, and pulse_rate are out of range")


def fitness(matrix, start_node, route):
    """Tính chi phí đi từ ``start_node`` qua các thành phố trong ``route`` rồi quay về điểm xuất phát."""
    return tour_cost(matrix, [start_node, *route, start_node])
