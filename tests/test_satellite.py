from datetime import date
from io import BytesIO

import pytest
from PIL import Image

from semiconductor_shock_monitor.satellite import (
    SatelliteImage,
    before_and_after,
    box_around,
    cloud_percent,
    contains,
    full_photos,
    same_day_in,
)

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


def test_leap_day_moves_to_28_february():
    assert same_day_in(2021, date(2024, 2, 29)) == date(2021, 2, 28)
    assert same_day_in(2020, date(2026, 10, 23)) == date(2020, 10, 23)


def test_slider_shows_the_old_photo_on_the_left():
    def plain(colour):
        png = BytesIO()
        Image.new("RGB", (100, 100), colour).save(png, "PNG")
        return SatelliteImage(date(2020, 1, 1), 0, png.getvalue())

    picture = before_and_after(plain("red"), plain("blue"), 50)
    assert picture.getpixel((10, 90)) == (255, 0, 0)
    assert picture.getpixel((90, 90)) == (0, 0, 255)
