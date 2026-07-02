from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

from shapely.geometry import Point, Polygon, mapping, shape

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PARK_BOUNDARY_PATH = PROJECT_ROOT / "data" / "pnm_limits_stri.geojson"

# Respaldo aproximado si no existe el GeoJSON oficial descargado.
# Coordenadas en orden longitud, latitud (WGS84 / EPSG:4326).
FALLBACK_PARK_POLYGON = Polygon(
    [
        (-79.5585, 9.0045),
        (-79.5435, 9.0065),
        (-79.5325, 8.9965),
        (-79.5355, 8.9860),
        (-79.5515, 8.9845),
        (-79.5600, 8.9930),
        (-79.5585, 9.0045),
    ]
)


def _load_park_polygon() -> Polygon:
    if PARK_BOUNDARY_PATH.exists():
        data = json.loads(PARK_BOUNDARY_PATH.read_text())
        features = data.get("features", [])
        if features:
            geometry = shape(features[0]["geometry"])
            if isinstance(geometry, Polygon):
                return geometry

    return FALLBACK_PARK_POLYGON


PARK_POLYGON = _load_park_polygon()


def validate_coordinates(latitude: float, longitude: float) -> None:
    if not -90 <= latitude <= 90:
        raise ValueError("La latitud debe estar entre -90 y 90.")
    if not -180 <= longitude <= 180:
        raise ValueError("La longitud debe estar entre -180 y 180.")


def point_from_latlon(latitude: float, longitude: float) -> Point:
    validate_coordinates(latitude, longitude)
    return Point(longitude, latitude)


def is_inside_pnm(latitude: float, longitude: float) -> bool:
    return PARK_POLYGON.contains(point_from_latlon(latitude, longitude))


def park_boundary_geojson() -> dict[str, Any]:
    return {
        "type": "Feature",
        "properties": {"name": "Parque Natural Metropolitano"},
        "geometry": mapping(PARK_POLYGON),
    }


def build_hotspots(points: list[dict[str, Any]]) -> list[dict[str, Any]]:
    if not points:
        return []

    return _grid_hotspots(points)


def _grid_hotspots(points: list[dict[str, Any]], decimals: int = 3) -> list[dict[str, Any]]:
    grouped: dict[tuple[float, float], list[dict[str, Any]]] = defaultdict(list)
    for point in points:
        key = (round(point["latitude"], decimals), round(point["longitude"], decimals))
        grouped[key].append(point)

    hotspots = []
    for (latitude, longitude), cluster_points in grouped.items():
        hotspots.append(
            {
                "latitude": latitude,
                "longitude": longitude,
                "count": len(cluster_points),
                "top_waste_type": Counter(p.get("waste_type") for p in cluster_points)
                .most_common(1)[0][0],
            }
        )
    return sorted(hotspots, key=lambda item: item["count"], reverse=True)
