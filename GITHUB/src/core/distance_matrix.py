"""Kiểm tra ma trận chi phí và tính khoảng cách giữa các điểm trên mặt phẳng."""
import math
from typing import Sequence

Number = int | float


def validate_distance_matrix(
    dist_matrix: Sequence[Sequence[Number]],
) -> list[list[float]]:
    """Kiểm tra ma trận và trả về một bản sao gồm các giá trị số.

    Hàm báo lỗi ``ValueError`` nếu ma trận không hợp lệ. Bài toán cần ít nhất
    hai thành phố nên hàm cũng từ chối ma trận rỗng và ma trận chỉ có một đỉnh.
    """

    if isinstance(dist_matrix, (str, bytes)):
        raise ValueError("dist_matrix must be a square sequence of rows")
    try:
        rows = list(dist_matrix)
    except TypeError as exc:
        raise ValueError("dist_matrix must be a square sequence of rows") from exc
    n = len(rows)
    if n < 2:
        raise ValueError("dist_matrix must contain at least two cities")

    result: list[list[float]] = []
    for row_index, row in enumerate(rows):
        if isinstance(row, (str, bytes)):
            raise ValueError(f"row {row_index} is not a numeric sequence")
        try:
            values = list(row)
        except TypeError as exc:
            raise ValueError(f"row {row_index} is not a numeric sequence") from exc
        if len(values) != n:
            raise ValueError(
                f"dist_matrix must be square: row {row_index} has {len(values)} values, expected {n}"
            )
        converted: list[float] = []
        for col_index, value in enumerate(values):
            if isinstance(value, bool):
                raise ValueError(f"distance at ({row_index}, {col_index}) is not numeric")
            try:
                number = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(
                    f"distance at ({row_index}, {col_index}) is not numeric"
                ) from exc
            if not math.isfinite(number) or number < 0:
                raise ValueError(
                    f"distance at ({row_index}, {col_index}) must be finite and non-negative"
                )
            converted.append(number)
        result.append(converted)
    return result


def validate_coords(coords: Sequence[Sequence[Number]] | None, n: int) -> list[list[float]] | None:
    """Kiểm tra và sao chép danh sách tọa độ hai chiều. Trả về ``None`` nếu dữ liệu không có tọa độ."""

    if coords is None:
        return None
    try:
        rows = list(coords)
    except TypeError as exc:
        raise ValueError("coords must be a sequence of coordinate pairs") from exc
    if len(rows) != n:
        raise ValueError(f"coords must contain exactly {n} points")
    result: list[list[float]] = []
    for index, point in enumerate(rows):
        try:
            values = list(point)
        except TypeError as exc:
            raise ValueError(f"coordinate {index} is not a numeric pair") from exc
        if len(values) != 2:
            raise ValueError(f"coordinate {index} must contain exactly two values")
        converted = []
        for value in values:
            try:
                number = float(value)
            except (TypeError, ValueError) as exc:
                raise ValueError(f"coordinate {index} contains a non-numeric value") from exc
            if not math.isfinite(number):
                raise ValueError(f"coordinate {index} contains a non-finite value")
            converted.append(number)
        result.append(converted)
    return result


def distance_matrix_from_coords(coords: Sequence[Sequence[Number]]) -> list[list[float]]:
    """Lập ma trận khoảng cách Euclid giữa các cặp điểm trên mặt phẳng."""

    points = validate_coords(coords, len(coords))
    assert points is not None
    return [
        [math.hypot(x1 - x2, y1 - y2) for x2, y2 in points]
        for x1, y1 in points
    ]
