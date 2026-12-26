"""World map of chip sites. Run with: streamlit run src/semiconductor_shock_monitor/dashboard.py"""

from datetime import date

import pandas as pd
import pydeck as pdk
import streamlit as st

from semiconductor_shock_monitor.chip_sites import ROLES, load_chip_sites
from semiconductor_shock_monitor.satellite import (
    SatelliteImage,
    before_and_after,
    find_latest_image,
    same_day_in,
)

FIRST_SITE_SHOWN = "Arizona campus"  # empty desert in 2020, a huge factory now
FIRST_PHOTO_YEAR = 2018
DEFAULT_BEFORE_YEAR = 2020

# These three colours stay distinguishable for colour-blind readers.
ROLE_COLOURS = {
    "light": dict(zip(ROLES, ("#257de0", "#f47230", "#00b894"))),
    "dark": dict(zip(ROLES, ("#338ced", "#e76624", "#00a888"))),
}


def hex_to_rgb(colour: str) -> list[int]:
    """Turn '#257de0' into [37, 125, 224], the format the map needs."""
    return [int(colour[i : i + 2], 16) for i in (1, 3, 5)]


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


def main() -> None:
    """Draw the page."""
    st.set_page_config(page_title="Chip supply-chain map", layout="wide")
    st.title("Where the chip supply chain sits")
    st.write("Selected sites of the eight companies in the study, plus three other large chipmakers.")

    theme = "dark" if st.context.theme.type == "dark" else "light"
    colours = ROLE_COLOURS[theme]
    sites = load_chip_sites()
    dots = sites.assign(colour=[hex_to_rgb(colours[role]) for role in sites["role"]])

    legend = " &nbsp;&nbsp; ".join(
        f'<span style="color:{colours[role]}">●</span> {role}' for role in ROLES
    )
    st.markdown(legend, unsafe_allow_html=True)

    layer = pdk.Layer(
        "ScatterplotLayer",
        data=dots,
        get_position="[longitude, latitude]",
        get_fill_color="colour",
        get_line_color=[255, 255, 255] if theme == "light" else [25, 25, 25],
        get_radius=1,
        radius_min_pixels=7,
        radius_max_pixels=7,
        stroked=True,
        line_width_min_pixels=2,
        pickable=True,
    )
    st.pydeck_chart(
        pdk.Deck(
            layers=[layer],
            initial_view_state=pdk.ViewState(latitude=30, longitude=10, zoom=0.9),
            map_style=None,  # follow the page's light or dark theme
            tooltip={"text": "{company}: {site}\n{city}, {country}\n{role}"},
        )
    )
    st.caption(
        "Hand-made list with approximate locations, not a complete map of the industry. "
        "Some dots overlap, so zoom in or use the table. "
        "Most locations were checked against OpenStreetMap."
    )
    st.dataframe(sites, hide_index=True)
    show_satellite_images(sites)


if __name__ == "__main__":
    main()
