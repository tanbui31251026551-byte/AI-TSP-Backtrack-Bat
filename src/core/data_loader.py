"""Đọc và kiểm tra ma trận chi phí cùng tọa độ các thành phố, nếu có.

Mô-đun chỉ dùng thư viện chuẩn của Python. Tệp JSON có thể chứa ma trận
hoặc một đối tượng có thêm tọa độ và điểm xuất phát. Trong tệp CSV,
mỗi dòng tương ứng với một hàng của ma trận chi phí.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


from src.core.distance_matrix import validate_distance_matrix, validate_coords, distance_matrix_from_coords








def load_dataset(path: str | Path) -> dict[str, Any]:
    """Đọc dữ liệu từ tệp JSON hoặc CSV và đưa về cùng một định dạng.

    Tệp JSON có thể chứa trực tiếp ma trận hoặc lưu ma trận trong trường
    ``dist_matrix`` hay ``distance_matrix``. Trường ``start_node`` chỉ thành phố
    xuất phát. Nếu chỉ có tọa độ ``coords``, hàm tính khoảng cách Euclid giữa
    các điểm. Tệp CSV phải chứa một ma trận vuông gồm các giá trị số.
    """

    source = Path(path)
    if not source.is_file():
        raise ValueError(f"dataset does not exist: {source}")
    suffix = source.suffix.lower()
    if suffix == ".json":
        try:
            payload = json.loads(source.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise ValueError(f"could not read JSON dataset: {source}") from exc
        if isinstance(payload, dict):
            raw_matrix = payload.get("dist_matrix", payload.get("distance_matrix"))
            if raw_matrix is None and "coords" in payload:
                raw_matrix = distance_matrix_from_coords(payload["coords"])
            coords = payload.get("coords")
            start_node = payload.get("start_node", 0)
        else:
            raw_matrix, coords, start_node = payload, None, 0
    elif suffix == ".csv":
        try:
            with source.open(newline="", encoding="utf-8") as handle:
                raw_matrix = [[float(value) for value in row] for row in csv.reader(handle)]
        except (OSError, ValueError, csv.Error) as exc:
            raise ValueError(f"could not read CSV dataset: {source}") from exc
        coords, start_node = None, 0
    else:
        raise ValueError("dataset format must be .json or .csv")

    if raw_matrix is None:
        raise ValueError("dataset must provide dist_matrix or coords")
    matrix = validate_distance_matrix(raw_matrix)
    if suffix == ".csv" and source.with_suffix(".json").is_file():
        companion = load_dataset(source.with_suffix(".json"))
        if companion["dist_matrix"] == matrix:
            return companion
    if isinstance(start_node, bool) or not isinstance(start_node, int):
        raise ValueError("start_node must be an integer")
    start = start_node
    if start < 0 or start >= len(matrix):
        raise ValueError(f"start_node must be in [0, {len(matrix) - 1}]")
    result = {
        "dist_matrix": matrix,
        "coords": validate_coords(coords, len(matrix)),
        "start_node": start,
    }
    if suffix == ".json" and isinstance(payload, dict):
        names = payload.get("city_names")
        if names is not None:
            if not isinstance(names, list) or len(names) != len(matrix) or any(not isinstance(name, str) or not name.strip() for name in names):
                raise ValueError("city_names must contain one nonempty name per city")
            result["city_names"] = names[:]
        for key in ("description", "distance_note", "units"):
            if key in payload:
                if not isinstance(payload[key], str):
                    raise ValueError(f"{key} must be text")
                result[key] = payload[key]
    return result


def save_dataset(path: str | Path, dataset: dict[str, Any]) -> None:
    """Kiểm tra dữ liệu rồi ghi vào tệp JSON."""

    matrix = validate_distance_matrix(dataset["dist_matrix"])
    coords = validate_coords(dataset.get("coords"), len(matrix))
    start_node = dataset.get("start_node", 0)
    if not isinstance(start_node, int) or isinstance(start_node, bool):
        raise ValueError("start_node must be an integer")
    if not 0 <= start_node < len(matrix):
        raise ValueError(f"start_node must be in [0, {len(matrix) - 1}]")
    payload: dict[str, Any] = {"dist_matrix": matrix, "start_node": start_node}
    if coords is not None:
        payload["coords"] = coords
    for key in ("city_names", "description", "distance_note", "units"):
        if key in dataset:
            payload[key] = dataset[key]
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2), encoding="utf-8")

