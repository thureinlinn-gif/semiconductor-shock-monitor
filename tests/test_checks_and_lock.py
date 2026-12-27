"""All prices and events here are INVENTED."""

import numpy as np
import pandas as pd
import pytest

from semiconductor_shock_monitor import rules_lock
from semiconductor_shock_monitor.checks import run_checks
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices
from semiconductor_shock_monitor.study import car_by_day, run_study


def invented_setup(gap=20):
    returns = daily_returns(make_invented_prices(0, event_row=1, days=700))
    rows = np.arange(145, 685, gap)
    events = pd.DataFrame({"row": rows, "event_type": ["export restriction", "military tension"] * (len(rows) // 2) + ["export restriction"] * (len(rows) % 2)})
    stocks = [name for name in returns if name != MARKET]
    returns.loc[events.loc[events["event_type"] == "export restriction", "row"], stocks] -= 0.03
    usable = np.arange(140, 690)
    return returns, stocks, events, pd.Series((usable // 63).astype(str), index=usable)


def test_every_check_finds_the_planted_effect():
    returns, stocks, events, quarters = invented_setup()
    result = run_checks(returns, MARKET, stocks, events, quarters, frozenset(range(140, 200)), draws=100)
    planted = result[result["event_type"] == "export restriction"].set_index("check")
    assert len(planted) == 12  # main result, eight stocks left out, and three other checks
    assert planted["average_car"].between(-0.04, -0.02).all()
    assert planted.loc["without the COVID crash", "events"] < planted.loc["main result", "events"]


def test_random_days_near_events_can_be_left_out():
    returns, _, events, quarters = invented_setup()
    options = {"draws": 100, "window": (0, 0)}
    near, _ = run_study(returns, MARKET, events, quarters, **options)
    assert near["placebo_p"].notna().all()
    far, _ = run_study(returns, MARKET, events, quarters, days_from_events=1, **options)
    assert near["average_car"].equals(far["average_car"])


def test_a_check_with_too_few_random_days_is_reported():
    returns, stocks, events, quarters = invented_setup(gap=3)
    result = run_checks(returns, MARKET, stocks, events, quarters, frozenset(), draws=5)
    assert "random days" in result.set_index("check").loc["random days far from events", "problem"]


def test_alpha_can_be_switched_off():
    market = pd.Series(np.random.default_rng(1).normal(0, 0.01, 200))
    returns = pd.DataFrame({"market": market, "stock": 0.001 + market})
    assert car_by_day(returns, "market", [150], (-1, 1), ())[150] == pytest.approx(0)
    assert car_by_day(returns, "market", [150], (-1, 1), (), use_alpha=False)[150] == pytest.approx(0.003)


def test_lock_needs_the_phrase_happens_once_and_notices_changes(tmp_path, monkeypatch):
    monkeypatch.setattr(rules_lock, "RULE_FILES", ("rules.txt",))
    rules, saved = tmp_path / "rules.txt", tmp_path / "lock.json"
    rules.write_bytes(b"one\ntwo\n")
    with pytest.raises(PermissionError):
        rules_lock.changed_since_lock(tmp_path, saved)
    with pytest.raises(ValueError, match="did not match"):
        rules_lock.lock("please continue", tmp_path, saved)
    rules_lock.lock("The rules are locked.", tmp_path, saved)
    with pytest.raises(ValueError, match="already"):
        rules_lock.lock("the rules are locked", tmp_path, saved)
    rules.write_bytes(b"one\r\ntwo\r\n")
    assert rules_lock.changed_since_lock(tmp_path, saved) == []
    rules.write_bytes(b"one\nthree\n")
    assert rules_lock.changed_since_lock(tmp_path, saved) == ["rules.txt"]
