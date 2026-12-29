"""All prices, events and earnings dates here are INVENTED."""

import numpy as np
import pandas as pd
import pytest

from semiconductor_shock_monitor.checks import run_checks
from semiconductor_shock_monitor.earnings import earnings_rows, run_earnings_check
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.final_study import rows_with_enough_history, run_final_study
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices
from semiconductor_shock_monitor.prices import TICKERS, check_prices
from semiconductor_shock_monitor.study import run_study

DRAWS = 100


def setup(first=140, last=690):
    returns = daily_returns(make_invented_prices(0, event_row=1, days=700))
    stocks = [name for name in returns if name != MARKET]
    returns["RSP"], returns["SOXX"] = returns[MARKET] * 1.01, returns[stocks].mean(axis=1)
    rows = np.arange(145, 685, 20)
    types = np.where(np.arange(len(rows)) % 2, "military tension", "export restriction")
    events = pd.DataFrame({"row": rows, "event_type": types})
    returns.loc[rows[::2], [*stocks, "SOXX"]] -= 0.03
    usable = np.arange(first, last)
    return returns, stocks, events, pd.Series((usable // 63).astype(str), index=usable)


def final(returns, stocks, events, quarters):
    reports = {stock: set() for stock in stocks}
    return run_final_study(returns, stocks, events, quarters, reports, DRAWS, MARKET)


def test_final_run_matches_the_locked_code_when_nothing_comes_before():
    returns, stocks, events, quarters = setup()
    results, checks, _ = final(returns, stocks, events, quarters)
    locked, _ = run_study(returns[[MARKET, *stocks]], MARKET, events, quarters, draws=DRAWS)
    pd.testing.assert_frame_equal(results.iloc[: len(locked)][locked.columns], locked.reset_index(drop=True))
    old = run_checks(returns, MARKET, stocks, events, quarters, frozenset(), "RSP", draws=DRAWS)
    for name in set(old["check"]) & set(checks["check"]) - {"without the COVID crash"}:
        assert checks.loc[checks["check"] == name, "holm_p"].tolist() == pytest.approx(old.loc[old["check"] == name, "holm_p"].tolist())


def test_earlier_events_are_not_measured():
    returns, stocks, events, quarters = setup(first=400)
    results, _, _ = final(returns, stocks, events, quarters)
    main = results[(results["measured"] == "eight stocks") & (results["window"] == "-1 to 1")]
    assert main["events"].sum() == (events["row"] >= 400).sum()


def test_days_without_enough_history_are_left_out():
    crowded = tuple(range(200, 260))
    assert rows_with_enough_history([199, 300], crowded) == [199]


def test_no_earnings_gives_the_main_result():
    returns, stocks, events, quarters = setup()
    table = run_earnings_check(returns[[MARKET, *stocks]], MARKET, stocks, events, quarters, {s: set() for s in stocks}, draws=DRAWS)
    main, _ = run_study(returns[[MARKET, *stocks]], MARKET, events, quarters, draws=DRAWS)
    assert table["average_car"].tolist() == pytest.approx(main["average_car"].tolist())
    assert table["holm_p"].tolist() == pytest.approx(main["holm_p"].tolist())


def test_a_stock_is_left_out_near_its_earnings():
    returns, stocks, events, quarters = setup()
    row = int(events["row"].iloc[0])
    returns.loc[row, stocks[0]] -= 0.80  # an invented earnings crash
    calm = {stock: set() for stock in stocks}
    args = (returns[[MARKET, *stocks]], MARKET, stocks, events, quarters)
    kept = run_earnings_check(*args, calm, draws=5)["average_car"].iloc[0]
    left_out = run_earnings_check(*args, calm | {stocks[0]: {row + 1}}, draws=5)["average_car"].iloc[0]
    assert left_out - kept > 0.005


def test_earnings_after_the_close_also_count_on_the_next_trading_day():
    days = pd.DatetimeIndex(["2021-01-07", "2021-01-08", "2021-01-11", "2021-01-12"])
    earnings = pd.DataFrame({"ticker": ["A", "B", "C"], "announced_new_york": ["2021-01-08 16:05", "2021-01-08 07:00", "2021-01-09 23:00"]})
    assert earnings_rows(earnings, days) == {"A": {1, 2}, "B": {1}, "C": {2}}


def test_final_prices_must_end_on_the_planned_day():
    table = pd.DataFrame(100.0, index=pd.to_datetime(["2026-12-07", "2026-12-08"]), columns=TICKERS)
    check_prices(table, final_test=True)
    with pytest.raises(ValueError, match="must end"):
        check_prices(table.iloc[:1], final_test=True)
