"""Di chuyển từng cá thể và điều chỉnh âm lượng, tần suất phát xung."""

from __future__ import annotations

import math
import random


def _swap_move(route: list[int], rng: random.Random) -> list[int]:
    result = route[:]
    if len(result) > 1:
        i, j = sorted(rng.sample(range(len(result)), 2))
        result[i], result[j] = result[j], result[i]
    return result


def _move_towards(route: list[int], target: list[int], rng: random.Random, moves: int) -> list[int]:
    """Đổi chỗ các thành phố để thứ tự trên tuyến dần khớp với ``target``.

    Mỗi lần đổi chỗ đưa ít nhất một thành phố về đúng vị trí. Hàm dừng khi
    hai tuyến trùng nhau hoặc đã đổi chỗ đủ ``max(1, moves)`` lần.
    """

    result = route[:]
    for _ in range(max(1, moves)):
        mismatches = [i for i, (left, right) in enumerate(zip(result, target)) if left != right]
        if not mismatches:
            break
        i = rng.choice(mismatches)
        j = result.index(target[i])
        result[i], result[j] = result[j], result[i]
    return result


def update_velocity(frequency, n):
    """Quy đổi tần số thành số lần đổi chỗ tối đa cho một bước di chuyển."""
    return max(1, int(round(frequency * max(1, n - 1))))


def update_position(route, best_route, rng, intensity, pulse_rate):
    """Đưa tuyến hiện tại gần hơn với tuyến tốt nhất hoặc thử đổi chỗ hai thành phố trên bản sao của tuyến tốt nhất."""
    if rng.random() > pulse_rate:
        return _move_towards(route, best_route, rng, intensity)
    return _swap_move(best_route[:], rng)


def update_signals(loudness, alpha, initial_pulse, gamma, iteration):
    """Điều chỉnh hai tham số khi tìm được tuyến tốt hơn."""
    loudness *= alpha
    pulse_rate = initial_pulse * (1.0 - math.exp(-gamma * (iteration + 1)))
    return loudness, pulse_rate
