"""Headlines here are INVENTED."""

import json
import re

import pandas as pd

from semiconductor_shock_monitor.chip_sites import ROLES, load_chip_sites
from semiconductor_shock_monitor.globe import globe_page, load_photos, site_name

EVENTS = pd.DataFrame({
    "day": pd.to_datetime(["2021-01-04", "2021-02-01"]),
    "event_type": ["military tension", "demand news"],
    "sites": [12, 30],
    "top_headline": ["Drill near Taiwan", "</script><script>alert(1)</script>"],
})


def page_data(page):
    return json.loads(re.search(r"const DATA = (.*);", page).group(1))


def test_globe_holds_every_site_and_the_newest_event_first():
    data = page_data(globe_page(load_chip_sites(), EVENTS, dict.fromkeys(ROLES, "#fff"), "2021"))
    assert len(data["sites"]) == len(load_chip_sites())
    assert [event["day"] for event in data["events"]] == ["01 Feb 2021", "04 Jan 2021"]
    assert data["straitEvents"] == 1


def test_every_site_has_a_2020_and_a_newer_photo_of_the_right_place():
    sites = load_chip_sites()
    photos = load_photos()
    assert set(photos) == {site_name(site) for site in sites.itertuples()}
    data = page_data(globe_page(sites, EVENTS, dict.fromkeys(ROLES, "#fff"), "2021"))
    for site, pair in zip(sites.itertuples(), data["photos"]):
        assert int(pair["before"]["date"][-4:]) <= 2020 < int(pair["after"]["date"][-4:])
        for photo in pair.values():
            west, south, east, north = map(float, photo["url"].split("/bbox/")[1].split("/")[0].split(","))
            assert west < site.longitude < east and south < site.latitude < north


def test_a_headline_cannot_run_as_code():
    page = globe_page(load_chip_sites(), EVENTS, dict.fromkeys(ROLES, "#fff"), "2021")
    assert "<script>alert" not in page
    assert page_data(page)["events"][0]["headline"] == "</script><script>alert(1)</script>"
    assert not re.search(r"__[A-Z_]+__", page)


def test_no_site_is_listed_twice():
    assert not load_chip_sites().duplicated(["latitude", "longitude"]).any()
