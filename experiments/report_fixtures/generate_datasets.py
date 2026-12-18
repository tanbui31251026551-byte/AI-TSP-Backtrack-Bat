"""Tạo các bộ dữ liệu TSP với tên thành phố trên thế giới. Dùng lại cùng seed để tạo lại từng bộ."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import unicodedata
from pathlib import Path


SIZES = (*range(5, 13), 15, 20, 30, 50, 60)
BASE_SEED = 20261210


def great_circle(origin, target):
    latitude_delta = math.radians(target[1] - origin[1])
    longitude_delta = math.radians(target[2] - origin[2])
    value = math.sin(latitude_delta / 2) ** 2 + math.cos(math.radians(origin[1])) * math.cos(math.radians(target[1])) * math.sin(longitude_delta / 2) ** 2
    return 12742.0 * math.asin(math.sqrt(min(1.0, value)))


def make_case(size: int, distribution: str, asymmetric: bool, seed: int) -> dict:
    generator = random.Random(seed)
    catalogue = json.loads(Path(__file__).with_name("world_cities.json").read_text(encoding="utf-8"))
    regions = [region[:] for region in catalogue["regions"]]
    for region in regions:
        generator.shuffle(region)
    generator.shuffle(regions)
    if distribution == "uniform":
        cities = [region[index] for index in range(10) for region in regions][:size]
    else:
        cities = [city for region in regions for city in region][:size]
    coords = [[city[2], -city[1]] for city in cities]
    matrix = []
    for origin, point in enumerate(cities):
        row = []
        for destination, target in enumerate(cities):
            distance = great_circle(point, target)
            if asymmetric and origin != destination:
                distance *= generator.uniform(1.0, 1.5)
            row.append(round(distance, 6))
        matrix.append(row)
    return {
        "dist_matrix": matrix,
        "coords": coords,
        "start_node": 0,
        "city_names": [city[0] for city in cities],
        "units": "km-equivalent" if asymmetric else "km",
        "description": f"World city visit: {size} real cities, {'regional groups' if distribution == 'clustered' else 'distributed across regions'}.",
        "distance_note": "Approximate great-circle distances from rounded city centers." + (" Simulated directional multipliers [1, 1.5]; not measured travel costs." if asymmetric else " Not road distances or flight schedules."),
        "metadata": {
            "source": "hand-curated world city catalogue; approximate rounded coordinates",
            "size": size,
            "distribution": distribution,
            "asymmetric": asymmetric,
            "seed": seed,
            "cost_model": "Haversine km with simulated directed multipliers [1, 1.5]" if asymmetric else "Haversine km; Earth radius 6371 km",
            "known_optimal_cost": None,
        },
    }


def write_case(directory: Path, name: str, payload: dict) -> dict:
    case_id = name
    city_labels = [unicodedata.normalize("NFKD", city.split(",")[0]).encode("ascii", "ignore").decode().lower().replace(" ", "_") for city in payload["city_names"][:3]]
    places = "_".join(city_labels)
    places = re.sub(r"[^a-z0-9_]", "", places)
    extra = len(payload["city_names"]) - 3
    direction = "directional_costs" if payload["metadata"]["asymmetric"] else "distances"
    prefix = "reference_" if payload["metadata"]["distribution"] == "fixture" else ""
    name = f"{prefix}{places}_and_{extra}_more_cities_{direction}"
    json_path = directory / f"{name}.json"
    csv_path = directory / f"{name}.csv"
    json_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        csv.writer(handle).writerows(payload["dist_matrix"])
    return {
        "name": name,
        "case_id": case_id,
        **payload["metadata"],
        "files": {path.suffix[1:]: {"path": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in (json_path, csv_path)},
    }


def generate_all(directory: Path) -> list[dict]:
    directory.mkdir(parents=True, exist_ok=True)
    manifest = []
    for size in SIZES:
        for distribution_index, distribution in enumerate(("uniform", "clustered")):
            for asymmetric in (False, True):
                seed = BASE_SEED + size * 100 + distribution_index * 10 + int(asymmetric)
                direction = "asymmetric" if asymmetric else "symmetric"
                name = f"n{size:02d}_{distribution}_{direction}"
                manifest.append(write_case(directory, name, make_case(size, distribution, asymmetric, seed)))
    for asymmetric in (False, True):
        payload = make_case(5, "clustered", asymmetric, BASE_SEED)
        matrix = payload["dist_matrix"]
        def enumerate_tours(path, remaining):
            if not remaining:
                closed = path + [0]
                return sum(matrix[origin][destination] for origin, destination in zip(closed, closed[1:]))
            return min(enumerate_tours(path + [city], remaining - {city}) for city in remaining)
        payload["metadata"]["distribution"] = "fixture"
        payload["metadata"]["known_optimal_cost"] = enumerate_tours([0], set(range(1, 5)))
        direction = "asymmetric" if asymmetric else "symmetric"
        manifest.append(write_case(directory, f"fixture_n05_ring_{direction}", payload))
    (directory / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parent)
    arguments = parser.parse_args()
    manifest = generate_all(arguments.output_dir)
    print(f"Generated {len(manifest)} cases ({len(manifest) * 2} JSON/CSV files) and manifest.json")


if __name__ == "__main__":
    main()
