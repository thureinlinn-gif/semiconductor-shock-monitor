"""Dashboard with the chip globe, study results, satellite photos and news timeline. Run with: streamlit run src/semiconductor_shock_monitor/dashboard.py"""

from datetime import date
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

from semiconductor_shock_monitor.chip_sites import ROLES, load_chip_sites
from semiconductor_shock_monitor.globe import globe_page
from semiconductor_shock_monitor.labelling import EVENT_TYPES
from semiconductor_shock_monitor.results import show_results, show_summary
from semiconductor_shock_monitor.satellite import (
    SatelliteImage,
    before_and_after,
    find_latest_image,
    same_day_in,
)

FIRST_SITE_SHOWN = "Arizona campus"  # empty desert in 2020, a huge factory now
FIRST_PHOTO_YEAR = 2018
DEFAULT_BEFORE_YEAR = 2020

OUTPUTS_FOLDER = Path(__file__).parents[2] / "outputs"
PERIOD = "2020 to November 2026"

# These three colours stay distinguishable for colour-blind readers.
ROLE_COLOURS = {
    "light": dict(zip(ROLES, ("#257de0", "#f47230", "#00b894"))),
    "dark": dict(zip(ROLES, ("#338ced", "#e76624", "#00a888"))),
}


@st.cache_data(ttl="6h", show_spinner="Finding a clear image...")
def cached_image(
    latitude: float, longitude: float, up_to: date | None = None
) -> SatelliteImage | None:
    """Remember each image for six hours, so the free service is not asked twice."""
    return find_latest_image(latitude, longitude, up_to)


def show_satellite_images(sites: pd.DataFrame) -> None:
    """Let the reader pick a site and slide between an older photo and the latest one."""
    st.header("See a site change from space")
    names = sites["company"] + ": " + sites["site"] + ", " + sites["city"]
    start = sites["site"].tolist().index(FIRST_SITE_SHOWN)
    site_column, year_column = st.columns([3, 1])
    chosen = site_column.selectbox("Chip site", sites.index, index=start, format_func=names.get)
    years = range(FIRST_PHOTO_YEAR, date.today().year)
    year = year_column.selectbox("Compare with", years, index=years.index(DEFAULT_BEFORE_YEAR))
    place = float(sites.loc[chosen, "latitude"]), float(sites.loc[chosen, "longitude"])
    try:
        after = cached_image(*place)
        before = cached_image(*place, same_day_in(year, after.taken_on)) if after else None
    except (OSError, ValueError, KeyError):
        st.warning("The free image service did not answer. Please try again later.")
        return
    if after is None:
        st.info("No clear image was found for this site.")
        return
    if before is None:
        st.info("No older image was found for that year, so only the latest is shown.")
        st.image(after.png, width=640, caption=f"{names[chosen]}, {after.taken_on:%d %b %Y}")
        cloud = f"{after.cloud_percent:.0f}%"
    else:
        percent = st.slider("Slide between before and after", 0, 100, 50, format="%d%%", width=640)
        st.image(before_and_after(before, after, percent), width=640, caption=names[chosen])
        cloud = f"{before.cloud_percent:.0f}% (before) and {after.cloud_percent:.0f}% (after)"
    st.caption(
        "Not live. The view is about 4 km wide and each pixel covers about 10 metres. "
        f"Estimated cloud: {cloud}; thin cloud can be missed. "
        "Photos show land and buildings, not how many chips are made. "
        "For illustration only; they play no part in the study. "
        f"Contains modified Copernicus Sentinel data {before.taken_on.year if before else ''} "
        f"{after.taken_on.year}, from Microsoft Planetary Computer."
    )


def load_years(name: str) -> pd.DataFrame:
    """Join the practice and test years of one kind of file."""
    files = sorted(OUTPUTS_FOLDER.glob(f"{name}_20*.csv"))
    if not files:
        return pd.DataFrame()
    return pd.concat([pd.read_csv(file, parse_dates=["day"]) for file in files], ignore_index=True)


def with_breaks(days: pd.DataFrame) -> pd.DataFrame:
    """Add an empty row inside each long gap, so the line stops instead of bridging it."""
    after_gap = days[days["day"].diff() > pd.Timedelta(days=6)]
    empty = pd.DataFrame({"day": after_gap["day"] - pd.Timedelta(days=1)})
    return pd.concat([days, empty]).sort_values("day")


def show_news_timeline(theme: str) -> None:
    """Show how much news of one type there was, with a dot on every event found."""
    st.header("When chip news spiked")
    daily, events = load_years("daily_news"), load_years("events")
    if daily.empty or events.empty:
        st.info("Run scripts/find_events.py first.")
        return
    event_type = st.selectbox("Type of news", EVENT_TYPES, format_func=str.capitalize)
    daily = daily[daily["event_type"] == event_type].assign(level=lambda t: t["share"] * 10_000)
    events = events[events["event_type"] == event_type].merge(daily[["day", "level"]], on="day")

    line_colour, dot_colour = list(ROLE_COLOURS[theme].values())[:2]
    st.markdown(f'<span style="color:{dot_colour}">●</span> Event found', unsafe_allow_html=True)
    x = alt.X("day:T", title=None, axis=alt.Axis(format="%b %Y", tickCount=8))
    y = alt.Y("level:Q", title="Headlines per 10,000 articles")
    line = alt.Chart(with_breaks(daily)).mark_line(color=line_colour, strokeWidth=1.5).encode(x=x, y=y)
    dots = alt.Chart(events).mark_circle(color=dot_colour, size=90, opacity=1).encode(
        x=x,
        y=y,
        tooltip=[
            alt.Tooltip("day:T", title="Trading day", format="%d %b %Y"),
            alt.Tooltip("top_headline:N", title="Most copied headline"),
            alt.Tooltip("times_usual:Q", title="Times the usual level", format=".1f"),
            alt.Tooltip("sites:Q", title="News sites"),
        ],
    )
    st.altair_chart(line + dots)
    st.caption(
        f"{PERIOD}. An event is a day with at least 3 times the usual share of news, on at "
        "least 10 sites. The line breaks where too much news data is missing. Some events are "
        "mistakes made by the keyword rules. This shows news, not stock reactions."
    )
    shown = events[["day", "top_headline", "times_usual", "sites"]].assign(
        day=events["day"].dt.date, times_usual=events["times_usual"].round(1)
    ).sort_values("day", ascending=False)
    names = {"day": "Trading day", "top_headline": "Most copied headline",
             "times_usual": "Times the usual level", "sites": "News sites"}
    with st.expander(f"See all {len(shown)} events as a table"):
        st.dataframe(shown.rename(columns=names), hide_index=True)


def main() -> None:
    """Draw the page."""
    st.set_page_config(page_title="Chip Shock Monitor", layout="wide")
    st.title("Semiconductor Supply-Chain Shock Monitor")
    show_summary(OUTPUTS_FOLDER)
    st.header("Chip supply-chain globe")
    st.write("Drag to spin and scroll to zoom. Click a dot to compare a 2020 satellite photo with a recent one.")

    theme = "dark" if st.context.theme.type == "dark" else "light"
    sites = load_chip_sites()
    events = load_years("events")
    if events.empty:
        events = pd.DataFrame(columns=["day", "event_type", "sites", "top_headline"])
    # The globe is always dark, so it always uses the dark colours.
    st.iframe(globe_page(sites, events, ROLE_COLOURS["dark"], PERIOD), height=640)
    st.caption(
        "Photos are recent, not live, and play no part in the study. Hand-made selection with approximate locations, not every chip plant in the world. "
        "Most locations were checked against OpenStreetMap. The news list is from the study period "
        "and is not live. Only military tension news has a place on the globe, because our "
        "headlines do not say where other news happened."
    )
    with st.expander(f"See all {len(sites)} chip sites as a table"):
        st.dataframe(sites.rename(columns=str.capitalize), hide_index=True)
    show_results(OUTPUTS_FOLDER, list(ROLE_COLOURS[theme].values())[:2])
    show_satellite_images(sites)
    show_news_timeline(theme)


if __name__ == "__main__":
    main()
