"""Load and check the hand-made list of chip sites."""

from pathlib import Path

import pandas as pd

SITES_FILE = Path(__file__).parent / "reference" / "chip_sites.csv"
ROLES = ("Chipmaking", "Equipment", "Chip design")


def load_chip_sites(path: Path = SITES_FILE) -> pd.DataFrame:
    """Return the site list, or raise ValueError if a row is unusable."""
    sites = pd.read_csv(path)
    if sites.isna().any().any():
        raise ValueError("The chip site list has an empty cell.")
    if not sites["role"].isin(ROLES).all():
        raise ValueError(f"Every role must be one of {ROLES}.")
    on_earth = sites["latitude"].between(-90, 90) & sites["longitude"].between(-180, 180)
    if not on_earth.all():
        raise ValueError("A latitude or longitude is out of range.")
    return sites
