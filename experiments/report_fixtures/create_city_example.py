"""Tạo ví dụ TSP từ tọa độ gần đúng của trung tâm sáu thành phố Việt Nam."""
import json
import math
from pathlib import Path


def create_example():
    cities = [
        ("Hồ Chí Minh", 10.78, 106.70),
        ("Cần Thơ", 10.04, 105.79),
        ("Nha Trang", 12.24, 109.19),
        ("Đà Nẵng", 16.05, 108.20),
        ("Huế", 16.46, 107.59),
        ("Hà Nội", 21.03, 105.85),
    ]
    matrix = []
    for _, origin_latitude, origin_longitude in cities:
        row = []
        for _, target_latitude, target_longitude in cities:
            delta_latitude = math.radians(target_latitude - origin_latitude)
            delta_longitude = math.radians(target_longitude - origin_longitude)
            haversine = math.sin(delta_latitude / 2) ** 2 + math.cos(math.radians(origin_latitude)) * math.cos(math.radians(target_latitude)) * math.sin(delta_longitude / 2) ** 2
            row.append(round(6371.0 * 2 * math.asin(math.sqrt(min(1.0, haversine))), 3))
        matrix.append(row)
    return {
        "city_names": [city[0] for city in cities],
        "coords": [[city[2], -city[1]] for city in cities],
        "locations_lat_lon": [[city[1], city[2]] for city in cities],
        "dist_matrix": matrix,
        "start_node": 0,
        "units": "km",
        "description": "Vietnam city visit: start in Hồ Chí Minh, visit five other cities once, then return home.",
        "distance_note": "Approximate straight-line distances between rounded city centers; not road distances or an actual flight schedule.",
        "distance_method": "Haversine on a sphere of radius 6371 km; illustrative, hand-selected approximate coordinates.",
    }


if __name__ == "__main__":
    destination = Path(__file__).with_name("vietnam_city_visit.json")
    destination.write_text(json.dumps(create_example(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Created {destination.name}")
