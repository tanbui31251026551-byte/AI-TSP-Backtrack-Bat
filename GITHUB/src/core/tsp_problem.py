"""Mô tả dữ liệu đầu vào của bài toán TSP và cách tính chi phí một chu trình."""
from dataclasses import dataclass
from typing import Any, Sequence
from src.core.distance_matrix import validate_distance_matrix, validate_coords

def tour_cost(dist_matrix: Sequence[Sequence[float]], path: Sequence[int]) -> float:
    """Cộng chi phí từng chặng trong ``path``. Để khép chu trình, đỉnh cuối phải trùng với đỉnh đầu."""

    if len(path) < 2:
        raise ValueError("a closed tour must contain at least two path entries")
    return float(sum(dist_matrix[a][b] for a, b in zip(path, path[1:])))


@dataclass
class TSPProblem:
    dist_matrix: list[list[float]]
    start_node: int = 0
    coords: list[list[float]] | None = None

    def __post_init__(self):
        self.dist_matrix = validate_distance_matrix(self.dist_matrix)
        if isinstance(self.start_node, bool) or not isinstance(self.start_node, int) or not 0 <= self.start_node < len(self.dist_matrix):
            raise ValueError("start_node must be a valid city index")
        self.coords = validate_coords(self.coords, len(self.dist_matrix))

    @classmethod
    def from_dataset(cls, dataset: dict[str, Any]):
        return cls(dataset["dist_matrix"], dataset.get("start_node", 0), dataset.get("coords"))

    def cost(self, path: Sequence[int]) -> float:
        return tour_cost(self.dist_matrix, path)
