from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from semiconductor_shock_monitor import dashboard, satellite
from semiconductor_shock_monitor.chip_sites import load_chip_sites

STUDY_TICKERS = {"TSM", "NVDA", "ASML", "AMD", "INTC", "MU", "AMAT", "LRCX"}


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


def no_internet(latitude, longitude):
    raise OSError("invented connection failure")


def test_dashboard_still_works_when_the_image_service_is_down(monkeypatch):
    monkeypatch.setattr(satellite, "find_latest_image", no_internet)
    app = AppTest.from_file(dashboard.__file__, default_timeout=60).run()
    assert not app.exception
    assert len(app.dataframe[0].value) == len(load_chip_sites())
    assert "did not answer" in app.warning[0].value
