"""Sort English headlines into event types with word lists.

The lists are copied from study-design.md. They are guesses until checked against
hand-labelled headlines, and may only change before the rules are locked.
A * at the end of a word matches any ending.
"""

import re
from dataclasses import dataclass
from functools import cache

CHIP_WORDS = (
    "semiconductor*", "chip", "chips", "chipmaker*", "chipmaking", "microchip*", "DRAM", "NAND",
    "lithography", "TSMC", "Taiwan Semiconductor", "Nvidia", "ASML", "AMD", "Intel", "Micron",
    "Applied Materials", "Lam Research", "SMIC",
)
NOT_CHIP_WORDS = (
    "blue chip*", "blue-chip*", "bargaining chip*", "chip in", "chip away", "chips away", "potato chip*", "chocolate chip*",
    "fish and chips", "poker", "casino", "macular", "intel official*", "intel report",
    "intel agenc*", "intel on", "intel investigation*", "intel leader*", "US intel", "House intel",
    "Senate intel", "Russia bounty", "eat chips", "eating chips", "chip shop*", "frozen chip*",
    "apple chips", "corn chip*", "kale chip*",
)
PETS = ("dog", "cat", "pet")

EXPORT_WORDS = (
    "export control*", "export curb*", "export ban*", "export restriction*", "export licen*",
    "entity list", "blacklist*", "sanction*", "embargo*", "chip ban",
)
LIMIT_WORDS = ("ban", "bans", "banned", "curb*", "restrict*", "block*")
NOT_EXPORT_WORDS = ("takeover*",)  # blocking a company sale is not an export limit
LIMITED_PLACES = ("China", "Chinese", "Beijing", "Huawei", "Russia*")
EXPORT_EASING = ("ease*", "lift*", "relax*", "resume*", "suspend*", "rescind*", "waive*")

TAIWAN_WORDS = ("Taiwan", "Taipei")
MILITARY_WORDS = (
    "military", "drill*", "warship*", "warplane*", "fighter jet*", "missile*", "invasion",
    "invade*", "blockade", "incursion*", "live-fire", "air defense zone",
)

SUPPLY_WORDS = (
    "shortage*", "outage*", "halt*", "shutdown*", "disrupt*", "factory fire", "plant fire",
    "blaze", "earthquake", "typhoon", "drought", "power cut*", "blackout*", "contaminat*",
    "lockdown*", "walkout*",
)
SHORTAGE_EASING = ("ease*", "easing", "ends", "over")

SUBSIDY_WORDS = (
    "subsidy", "subsidies", "subsidis*", "subsidiz*", "CHIPS Act", "chips bill", "tax credit*", "state aid", "incentive*",
    "industrial policy", "federal funding", "government funding",
)
DEMAND_WORDS = (
    "demand", "orders", "outlook", "forecast*", "glut", "oversupply", "inventor*", "slump*",
    "downturn",
)
# Adverts for market research reports nearly always contain this word.
NOT_DEMAND_WORDS = ("market", "industry analysis", "industry report", "competitive landscape", "CAGR")


@dataclass(frozen=True)
class Label:
    """The type given to a headline. `easing` marks news that loosens a limit or shortage."""

    event_type: str
    easing: bool = False


@cache  # build each pattern once, because it is used on every headline
def word_pattern(words: tuple[str, ...]) -> str:
    """Turn a word list into one search pattern that works in both Python and BigQuery."""
    pieces = [re.escape(word).replace(r"\*", r"\w*").replace(r"\ ", r"\s+") for word in words]
    return r"(?i)\b(?:" + "|".join(pieces) + r")\b"


def has_any(headline: str, words: tuple[str, ...]) -> bool:
    """Return True if the headline contains any listed word, ignoring capital letters."""
    return re.search(word_pattern(words), headline) is not None


def is_about_chips(headline: str) -> bool:
    """Return True if the headline passes the chip filter."""
    if has_any(headline, NOT_CHIP_WORDS):
        return False
    if has_any(headline, ("microchip*",)) and has_any(headline, PETS):
        return False
    return has_any(headline, CHIP_WORDS)


def classify(headline: str) -> Label | None:
    """Return the first matching type in the study design's order, or None.

    Chip tariffs get their own "tariff" label, outside the five study types.
    """
    chips = is_about_chips(headline)
    limits_a_place = (
        has_any(headline, LIMIT_WORDS)
        and has_any(headline, LIMITED_PLACES)
        and not has_any(headline, NOT_EXPORT_WORDS)
    )
    if chips and (has_any(headline, EXPORT_WORDS) or limits_a_place):
        return Label("export restriction", easing=has_any(headline, EXPORT_EASING))
    if has_any(headline, TAIWAN_WORDS) and has_any(headline, MILITARY_WORDS):
        return Label("military tension")
    if chips and has_any(headline, SUPPLY_WORDS):
        easing = has_any(headline, ("shortage*",)) and has_any(headline, SHORTAGE_EASING)
        return Label("supply disruption", easing=easing)
    if chips and has_any(headline, ("tariff*",)):
        return Label("tariff")
    if chips and has_any(headline, SUBSIDY_WORDS):
        return Label("subsidy or policy")
    if chips and has_any(headline, DEMAND_WORDS) and not has_any(headline, NOT_DEMAND_WORDS):
        return Label("demand news")
    return None
