import pytest

from app.services.geospatial import build_hotspots, is_inside_pnm, validate_coordinates


def test_validate_coordinates_rejects_invalid_latitude():
    with pytest.raises(ValueError):
        validate_coordinates(120, -79.545)


def test_pnm_point_is_inside_approximate_boundary():
    assert is_inside_pnm(8.995, -79.545)


def test_build_hotspots_returns_clusters():
    points = [
        {"latitude": 8.995, "longitude": -79.545, "waste_type": "Plástico"},
        {"latitude": 8.996, "longitude": -79.545, "waste_type": "Plástico"},
        {"latitude": 9.001, "longitude": -79.548, "waste_type": "Papel"},
        {"latitude": 9.002, "longitude": -79.548, "waste_type": "Papel"},
    ]

    hotspots = build_hotspots(points)

    assert hotspots
    assert sum(item["count"] for item in hotspots) == len(points)
