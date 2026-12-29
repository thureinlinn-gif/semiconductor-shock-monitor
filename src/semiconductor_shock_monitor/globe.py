"""Build the interactive globe. It uses MapLibre, a free open-source map tool that needs no key."""

import json
from importlib.resources import files
from pathlib import Path

import pandas as pd

PHOTOS_FILE = Path(__file__).parent / "reference" / "site_photos.json"
MAPLIBRE_VERSION = "5.24.2"
# These codes make the browser refuse the map tool if its files were ever tampered with.
JS_CODE = "sha384-X6kbdejl82fAIaiA17OIV7LfhWyT6rQvwuUjE6h1+vcrMM+DMjVkzy6lgHDrNksF"
CSS_CODE = "sha384-uTttxo/aOKbdE5RlD/SPzSDoDmNvGlUYPjONi2MN/b7c9HPSvW07OIuyP7uL6jxK"


def site_name(site) -> str:
    """Return the name used to match a site with its photos."""
    return f"{site.company}: {site.site}, {site.city}"


def load_photos() -> dict:
    """Return each site's before and after photo, or nothing if none have been chosen yet."""
    return json.loads(PHOTOS_FILE.read_text(encoding="utf-8")) if PHOTOS_FILE.exists() else {}


def globe_page(sites: pd.DataFrame, events: pd.DataFrame, colours: dict[str, str], period: str) -> str:
    """Return a complete web page with the globe and the list of news events, newest first."""
    photos = load_photos()
    newest_first = events.sort_values("day", ascending=False)
    data = {
        "sites": sites.to_dict("records"),
        "photos": [photos.get(site_name(site)) for site in sites.itertuples()],  # same order as sites
        "events": [
            {
                "day": f"{event.day:%d %b %Y}",
                "type": event.event_type.capitalize(),
                "sites": int(event.sites),
                "headline": event.top_headline,
            }
            for event in newest_first.itertuples()
        ],
        "colours": colours,
        "period": period,
        "straitEvents": int((events["event_type"] == "military tension").sum()),
    }
    page = files("semiconductor_shock_monitor").joinpath("reference/globe.html").read_text(encoding="utf-8")
    for name, value in (
        ("__VERSION__", MAPLIBRE_VERSION), ("__JS_SRI__", JS_CODE), ("__CSS_SRI__", CSS_CODE),
        # Without this, a headline containing "</script>" could break out of the data.
        ("__DATA__", json.dumps(data).replace("<", "\\u003c")),
    ):
        page = page.replace(name, value)
    return page
