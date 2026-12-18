"""Đo thời gian chạy thuật toán bằng đồng hồ có độ phân giải cao, không bị ảnh hưởng khi chỉnh giờ hệ thống."""
from time import perf_counter


class Timer:
    def __init__(self):
        self.started = perf_counter()

    def elapsed(self):
        return perf_counter() - self.started
