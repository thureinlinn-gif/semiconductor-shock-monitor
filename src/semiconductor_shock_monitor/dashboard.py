"""World map of chip sites. Run with: streamlit run src/semiconductor_shock_monitor/dashboard.py"""

import pandas as pd
import pydeck as pdk
import streamlit as st

from semiconductor_shock_monitor.chip_sites import ROLES, load_chip_sites
from semiconductor_shock_monitor.satellite import SatelliteImage, find_latest_image

# These three colours stay distinguishable for colour-blind readers.
ROLE_COLOURS = {
    "light": dict(zip(ROLES, ("#257de0", "#f47230", "#00b894"))),
    "dark": dict(zip(ROLES, ("#338ced", "#e76624", "#00a888"))),
}


def hex_to_rgb(colour: str) -> list[int]:
    """Turn '#257de0' into [37, 125, 224], the format the map needs."""
    return [int(colour[i : i + 2], 16) for i in (1, 3, 5)]


@st.cache_data(ttl="6h", show_spinner="Finding the latest clear image...")
def cached_image(latitude: float, longitude: float) -> SatelliteImage | None:
    """Remember each image for six hours, so the free service is not asked twice."""
    return find_latest_image(latitude, longitude)


def show_satellite_image(sites: pd.DataFrame) -> None:
    """Let the reader pick a site and see it from space."""
    st.header("See a site from space")
    names = sites["company"] + ": " + sites["site"] + ", " + sites["city"]
    chosen = st.selectbox("Chip site", sites.index, format_func=names.get)
    site = sites.loc[chosen]
    try:
        image = cached_image(float(site["latitude"]), float(site["longitude"]))
    except (OSError, ValueError, KeyError):
        st.warning("The free image service did not answer. Please try again later.")
        return
    if image is None:
        st.info("No clear image was found for this site.")
        return
    st.image(image.png, width=640, caption=f"{names[chosen]}, taken {image.taken_on:%d %b %Y}")
    st.caption(
        "Latest clear image found, not live. The view is about 4 km wide and each pixel covers "
        f"about 10 metres. Cloud or its shadow covers about {image.cloud_percent:.0f}% of this view. "
        "For illustration only; it plays no part in the study. "
        f"Contains modified Copernicus Sentinel data {image.taken_on.year}, "
        "from Microsoft Planetary Computer."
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
    show_satellite_image(sites)


if __name__ == "__main__":
    main()
