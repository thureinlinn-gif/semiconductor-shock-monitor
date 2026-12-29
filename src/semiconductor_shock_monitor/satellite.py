"""Find the latest clear satellite image of a place. For illustration only, never for the study.

Images come from Sentinel-2, a free European satellite, through Microsoft's Planetary Computer.
No account or key is needed.
"""

import json
from dataclasses import dataclass
from datetime import date, timedelta
from io import BytesIO
from math import cos, radians
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from PIL import Image, ImageDraw, ImageFont

SEARCH_URL = "https://planetarycomputer.microsoft.com/api/stac/v1/search"
IMAGE_URL = "https://planetarycomputer.microsoft.com/api/data/v1/item/bbox"
COLLECTION = "sentinel-2-l2a"
MAX_PHOTO_CLOUD_PERCENT = 70  # skip photos that are almost all cloud
CLEAR_SITE_PERCENT = 5
MAX_PHOTOS_CHECKED = 15
CLOUD_CLASSES = {3, 8, 9, 10}  # shadow, likely cloud, cloud, thin cloud
KM_PER_DEGREE = 111.32

Box = tuple[float, float, float, float]  # west, south, east, north


@dataclass(frozen=True)
class SatelliteImage:
    """One photo and the facts needed to describe it honestly."""

    taken_on: date
    cloud_percent: float
    png: bytes
    photo_id: str = ""


def box_around(latitude: float, longitude: float, width_km: float = 4) -> Box:
    """Return a square box centred on a place."""
    half_height = width_km / 2 / KM_PER_DEGREE
    half_width = half_height / cos(radians(latitude))
    return (
        longitude - half_width,
        latitude - half_height,
        longitude + half_width,
        latitude + half_height,
    )


def contains(ring: list[list[float]], x: float, y: float) -> bool:
    """Return True if a point is inside a polygon, by counting the edges to its right."""
    inside = False
    for (x1, y1, *_), (x2, y2, *_) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1:
            inside = not inside
    return inside


def full_photos(photos: list[dict], box: Box) -> list[dict]:
    """Return photos covering the whole box, newest first, at most one per day."""
    west, south, east, north = box
    corners = [(west, south), (west, north), (east, south), (east, north)]
    by_day = {}
    for photo in sorted(photos, key=lambda photo: photo["properties"]["datetime"], reverse=True):
        shape = photo["geometry"]
        if shape["type"] == "Polygon" and all(
            contains(shape["coordinates"][0], x, y) for x, y in corners
        ):
            by_day.setdefault(photo["properties"]["datetime"][:10], photo)
    return list(by_day.values())


def cloud_percent(classes: list[int]) -> float:
    """Return the share of pixels marked as cloud or cloud shadow, from 0 to 100."""
    return 100 * sum(value in CLOUD_CLASSES for value in classes) / len(classes)


def crop_url(photo_id: str, box: Box, pixels: int, **options: str) -> str:
    """Return the web address of one square cut-out of a photo."""
    place = ",".join(f"{edge:.5f}" for edge in box)
    query = urlencode({"collection": COLLECTION, "item": photo_id, **options})
    return f"{IMAGE_URL}/{place}/{pixels}x{pixels}.png?{query}"


def download_crop(photo: dict, box: Box, pixels: int, **options: str) -> bytes:
    """Download one square cut-out of a photo as a PNG."""
    with urlopen(crop_url(photo["id"], box, pixels, **options), timeout=30) as response:
        return response.read()


def site_cloud_percent(photo: dict, box: Box) -> float:
    """Measure cloud over the site itself, using the cloud map that comes with each photo."""
    # Classes 0 to 11 are stretched to 0 to 255 so they fit in a picture, then turned back.
    png = download_crop(photo, box, 100, assets="SCL", rescale="0,11")
    grey = Image.open(BytesIO(png)).convert("L")
    return cloud_percent([round(value * 11 / 255) for value in grey.tobytes()])


def same_day_in(year: int, day: date) -> date:
    """Return the same day in another year, so both photos show the same season."""
    if (day.month, day.day) == (2, 29):
        day = day.replace(day=28)
    return day.replace(year=year)


def before_and_after(before: SatelliteImage, after: SatelliteImage, percent: int) -> Image.Image:
    """Join two photos: `before` fills the left `percent` of the picture, `after` the rest."""
    left, picture = (Image.open(BytesIO(photo.png)).convert("RGB") for photo in (before, after))
    width, height = picture.size
    edge = round(width * percent / 100)
    picture.paste(left.crop((0, 0, edge, height)), (0, 0))
    draw = ImageDraw.Draw(picture)
    draw.rectangle((edge - 2, 0, edge + 1, height), fill="white")
    font = ImageFont.load_default(size=22)
    label = {"font": font, "fill": "white", "stroke_width": 3, "stroke_fill": "black"}
    if percent >= 25:
        draw.text((14, 12), f"{before.taken_on:%d %b %Y}", **label)
    if percent <= 75:
        draw.text((width - 14, 12), f"{after.taken_on:%d %b %Y}", anchor="ra", **label)
    return picture


def find_latest_image(
    latitude: float, longitude: float, up_to: date | None = None
) -> SatelliteImage | None:
    """Return the newest photo with a clear view of the site.

    With `up_to`, look only at the year ending on that day.

    If none of the recent photos is clear, return the least cloudy of them.
    """
    box = box_around(latitude, longitude)
    search = {
        "collections": [COLLECTION],
        "bbox": box,
        "query": {"eo:cloud_cover": {"lt": MAX_PHOTO_CLOUD_PERCENT}},
        "sortby": [{"field": "datetime", "direction": "desc"}],
        "limit": 60,
    }
    if up_to:
        search["datetime"] = f"{up_to - timedelta(days=365)}T00:00:00Z/{up_to}T23:59:59Z"
    request = Request(
        SEARCH_URL,
        data=json.dumps(search).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=30) as response:
        photos = full_photos(json.load(response)["features"], box)[:MAX_PHOTOS_CHECKED]

    best, best_cloud = None, 101.0
    for photo in photos:
        cloud = site_cloud_percent(photo, box)
        if cloud < best_cloud:
            best, best_cloud = photo, cloud
        if cloud <= CLEAR_SITE_PERCENT:
            break
    if best is None:
        return None
    return SatelliteImage(
        taken_on=date.fromisoformat(best["properties"]["datetime"][:10]),
        cloud_percent=best_cloud,
        png=download_crop(best, box, 800, assets="visual"),
        photo_id=best["id"],
    )
