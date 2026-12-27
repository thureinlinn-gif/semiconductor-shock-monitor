"""Every headline here is INVENTED."""

import pytest

from semiconductor_shock_monitor.keyword_rules import Label, classify, is_about_chips


@pytest.mark.parametrize(
    ("headline", "expected"),
    [
        ("New export controls hit chipmakers", Label("export restriction")),
        ("Chip sales to Huawei banned", Label("export restriction")),
        ("Officials lift export ban on chips", Label("export restriction", easing=True)),
        ("Warships seen near Taiwan", Label("military tension")),
        ("Earthquake stops semiconductor plant", Label("supply disruption")),
        ("Chip shortage is over, firms say", Label("supply disruption", easing=True)),
        ("Senate debates CHIPS Act", Label("subsidy or policy")),
        ("New tariffs on semiconductors", Label("tariff")),
        ("Micron raises outlook", Label("demand news")),
        ("Intel reports strong demand", Label("demand news")),
        ("Global Chip Market Outlook and Forecast", None),
        ("Lawmakers demand intel on spies", None),
        ("Biden orders more intel investigation", None),
        ("Chipmaker lists its subsidiary", None),
        ("Chipmaker shares rise as worries subside", None),
        ("Lawmakers back chip subsidies", Label("subsidy or policy")),
        ("Sanctions chip away at the dollar", None),
        ("Families eat chips in lockdown", None),
        ("Ministers block Chinese takeover of chip firm", None),
        ("Nvidia opens an office", None),
        ("Warships seen near Norway", None),
        ("Export controls on wheat", None),
    ],
)
def test_headline_gets_the_expected_type(headline, expected):
    assert classify(headline) == expected


def test_first_type_in_the_design_order_wins():
    assert classify("Export ban worsens chip shortage") == Label("export restriction")


@pytest.mark.parametrize(
    "headline",
    ["Blue chip stocks slip", "Dog found by its microchip", "Intel officials brief Congress", "Secret intel report leaked"],
)
def test_misleading_words_are_not_about_chips(headline):
    assert not is_about_chips(headline)


def test_only_whole_words_match():
    assert not is_about_chips("Chipotle opens a restaurant")
    assert is_about_chips("SEMICONDUCTORS in short supply")
