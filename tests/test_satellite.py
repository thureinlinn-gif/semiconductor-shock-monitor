import pytest

from semiconductor_shock_monitor.satellite import box_around, cloud_percent, contains, full_photos

SQUARE = [[0, 0], [10, 0], [10, 10], [0, 10], [0, 0]]
LEFT_HALF = [[0, 0], [5, 0], [5, 10], [0, 10], [0, 0]]


def invented_photo(name, day, ring):
    return {
        "id": name,
        "geometry": {"type": "Polygon", "coordinates": [ring]},
        "properties": {"datetime": day},
    }


def test_box_is_centred_and_wider_in_degrees_away_from_the_equator():
    west, south, east, north = box_around(60, 20, width_km=4)
    assert (west + east) / 2 == pytest.approx(20)
    assert (south + north) / 2 == pytest.approx(60)
    assert (east - west) == pytest.approx(2 * (north - south), rel=0.001)


def test_point_inside_and_outside_a_square():
    assert contains(SQUARE, 5, 5)
    assert not contains(SQUARE, 15, 5)


def test_partly_blank_photos_are_dropped_and_newest_comes_first():
    photos = [
        invented_photo("old", "2021-01-01", SQUARE),
        invented_photo("new", "2021-02-01", SQUARE),
        invented_photo("newest but half blank", "2021-03-01", LEFT_HALF),
    ]
    assert [photo["id"] for photo in full_photos(photos, (4, 4, 6, 6))] == ["new", "old"]


def test_cloud_share_counts_cloud_and_shadow_only():
    vegetation, shadow, cloud = 4, 3, 9
    assert cloud_percent([vegetation, vegetation, shadow, cloud]) == 50
