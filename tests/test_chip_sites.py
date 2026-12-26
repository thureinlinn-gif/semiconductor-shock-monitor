from datetime import date
from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
import streamlit as st
from PIL import Image
from streamlit.testing.v1 import AppTest

from semiconductor_shock_monitor import dashboard, satellite
from semiconductor_shock_monitor.chip_sites import load_chip_sites

STUDY_TICKERS = {"TSM", "NVDA", "ASML", "AMD", "INTC", "MU", "AMAT", "LRCX"}


@pytest.fixture(autouse=True)
def forget_saved_images():
    """Stop one test from reusing an image remembered by another."""
    st.cache_data.clear()


def test_every_study_company_is_on_the_map():
    assert STUDY_TICKERS <= set(load_chip_sites()["ticker"])


def test_impossible_latitude_is_rejected(tmp_path: Path):
    bad_file = tmp_path / "sites.csv"
    bad_file.write_text(
        "company,ticker,site,role,city,country,latitude,longitude\n"
        "Invented,NONE,Plant,Chipmaking,Nowhere,Nowhere,123,0\n"
    )
    with pytest.raises(ValueError, match="out of range"):
        load_chip_sites(bad_file)


def no_internet(*place):
    raise OSError("invented connection failure")


def test_dashboard_compares_with_the_same_season_of_an_older_year(monkeypatch):
    asked = []

    def invented_photo(latitude, longitude, up_to=None):
        asked.append(up_to)
        png = BytesIO()
        Image.new("RGB", (100, 100)).save(png, "PNG")
        return satellite.SatelliteImage(up_to or date(2026, 10, 23), 0, png.getvalue())

    monkeypatch.setattr(satellite, "find_latest_image", invented_photo)
    app = AppTest.from_file(dashboard.__file__, default_timeout=60).run()
    assert not app.exception
    assert asked == [None, date(2020, 10, 23)]


def test_dashboard_still_works_when_the_image_service_is_down(monkeypatch):
    monkeypatch.setattr(satellite, "find_latest_image", no_internet)
    app = AppTest.from_file(dashboard.__file__, default_timeout=60).run()
    assert not app.exception
    assert len(app.dataframe[0].value) == len(load_chip_sites())
    assert "did not answer" in app.warning[0].value


def test_the_line_stops_at_a_long_gap_but_not_at_a_weekend():
    days = pd.DataFrame({"day": pd.to_datetime(["2021-01-08", "2021-01-11", "2021-01-29"]), "level": 1.0})
    result = dashboard.with_breaks(days)
    assert result["level"].isna().tolist() == [False, False, True, False]
