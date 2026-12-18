"""Thử đổi hướng một đoạn tuyến để giảm chi phí."""

from __future__ import annotations

import random

from .bat_fitness import fitness


def _two_opt(route: list[int], matrix: list[list[float]], rng: random.Random) -> list[int]:
    if len(route) < 3:
        return route[:]
    i, j = sorted(rng.sample(range(len(route)), 2))
    candidate = route[:]
    candidate[i : j + 1] = reversed(candidate[i : j + 1])
    return candidate


def local_search(candidate, matrix, start_node, rng):
    """Thử đảo một đoạn tuyến và chỉ giữ thay đổi nếu tổng chi phí giảm.

    Với ma trận có hướng, các chặng trong đoạn đảo có thể đổi chi phí nên hàm
    tính lại chi phí của cả chu trình.
    """
    local = _two_opt(candidate, matrix, rng)
    return local if fitness(matrix, start_node, local) < fitness(matrix, start_node, candidate) else candidate
