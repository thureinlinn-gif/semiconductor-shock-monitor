"""Choose a clear older photo and a clear recent one of every chip site, for the globe's pop-ups.

Only dates and web addresses are saved, not pictures. Look at the new photos after running it.

All sites:   python scripts/choose_site_photos.py
Some sites:  python scripts/choose_site_photos.py Villach Dresden
"""

import argparse
import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date

from semiconductor_shock_monitor.chip_sites import load_chip_sites
from semiconductor_shock_monitor.globe import PHOTOS_FILE, load_photos, site_name
from semiconductor_shock_monitor.satellite import box_around, crop_url, find_latest_image, same_day_in

BEFORE_YEAR = 2020
PIXELS = 480
TRIES = 3
# The newest photos of these cities looked blank, cloudy, dark or snowy when checked by eye,
# although the automatic cloud check passed them. Search back from late summer instead.
SEARCH_BACK_FROM = dict.fromkeys(
    ("Pyeongtaek", "Camas", "Dresden", "Villach", "Chitose"), date(2026, 9, 15)
)


def find_with_retries(*place):
    """Ask again if the free service is briefly busy."""
    for attempt in range(TRIES):
        try:
            return find_latest_image(*place)
        except OSError:
            if attempt == TRIES - 1:
                raise


def choose(site) -> tuple[str, dict | None]:
    """Return the site's name and its two photos, or None if either is missing."""
    place = site.latitude, site.longitude
    after = find_with_retries(*place, SEARCH_BACK_FROM.get(site.city))
    before = find_with_retries(*place, same_day_in(BEFORE_YEAR, after.taken_on)) if after else None
    print(site_name(site), "done" if before else "NO PHOTOS", flush=True)
    if before is None:
        return site_name(site), None
    return site_name(site), {
        when: {
            "date": f"{photo.taken_on:%d %b %Y}",
            "cloud": round(photo.cloud_percent),
            "url": crop_url(photo.photo_id, box_around(*place), PIXELS, assets="visual"),
        }
        for when, photo in (("before", before), ("after", after))
    }


def main() -> None:
    """Look up the sites, a few at a time, then save the list."""
    parser = argparse.ArgumentParser(description="Choose the photos shown on the globe.")
    parser.add_argument("cities", nargs="*", help="only these cities; leave empty for every site")
    cities = parser.parse_args().cities
    sites = [site for site in load_chip_sites().itertuples() if not cities or site.city in cities]
    with ThreadPoolExecutor(max_workers=6) as pool:
        chosen = dict(pool.map(choose, sites))
    photos = load_photos() | {name: pair for name, pair in chosen.items() if pair}
    PHOTOS_FILE.write_text(json.dumps(photos, indent=1), encoding="utf-8")
    print(f"Looked up {len(chosen)} sites. The list now holds {len(photos)}.")


if __name__ == "__main__":
    main()
