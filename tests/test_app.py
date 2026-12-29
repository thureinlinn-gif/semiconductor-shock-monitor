from pathlib import Path

import streamlit as st
from streamlit.testing.v1 import AppTest

from semiconductor_shock_monitor import dashboard

PROJECT = Path(__file__).parents[1]


def test_the_online_start_file_opens_the_dashboard(monkeypatch):
    st.cache_data.clear()
    monkeypatch.setattr(dashboard, "cached_image", lambda *place: None)  # no internet needed
    app = AppTest.from_file(str(PROJECT / "app.py"), default_timeout=60).run()
    assert not app.exception
    assert "Did chip stocks react?" in [header.value for header in app.header]


def test_online_versions_match_the_tested_ones():
    tested = (PROJECT / "requirements-lock.txt").read_text().splitlines()
    online = (PROJECT / "requirements.txt").read_text().splitlines()
    assert all(line in tested for line in online if not line.startswith("#"))
