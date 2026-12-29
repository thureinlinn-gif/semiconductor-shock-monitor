"""The one-time final test on 2023 to November 2026.

Practice with INVENTED prices first:  python scripts/run_final_test.py --rehearse
The real test, once only:             python scripts/run_final_test.py
"""

import argparse

import numpy as np
import pandas as pd

from semiconductor_shock_monitor.earnings import earnings_rows
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.final_study import run_final_study
from semiconductor_shock_monitor.headlines import TEST_YEARS, YEARS
from semiconductor_shock_monitor.news_events import add_spikes, daily_news, find_events, usable_days
from semiconductor_shock_monitor.prices import STOCKS, TICKERS, check_prices
from semiconductor_shock_monitor.rules_lock import PROJECT, changed_since_lock
from semiconductor_shock_monitor.study_dates import NEWS_START, TEST_END, TEST_START, TUNING_END, TUNING_START

RAW, OUTPUTS = PROJECT / "data" / "raw", PROJECT / "outputs"
RESULTS = OUTPUTS / "final_results_2023_2026.csv"
CHANGE_LOG = PROJECT / "CHANGES_AFTER_LOCK.md"
KEY = ["day", "event_type"]


def refuse_if_not_allowed(rehearsal: bool) -> None:
    """Stop if the rules changed without being logged, or if the test was already run."""
    log = CHANGE_LOG.read_text(encoding="utf-8")
    unlogged = [name for name in changed_since_lock() if name not in log]
    if unlogged:
        raise SystemExit(f"Changed since the lock but not logged in {CHANGE_LOG.name}: {unlogged}")
    if RESULTS.exists() and not rehearsal:
        raise SystemExit("The final test has already been run. It may only be run once.")


def load_news(name: str) -> pd.DataFrame:
    """Join every year's file of one kind."""
    missing = [y for y in YEARS + TEST_YEARS if not (RAW / "gdelt" / f"{name}_{y}.csv.gz").exists()]
    if missing:
        raise SystemExit(f"Download these years first: {missing}")
    parts = (pd.read_csv(RAW / "gdelt" / f"{name}_{y}.csv.gz") for y in YEARS + TEST_YEARS)
    return pd.concat(parts, ignore_index=True)


def main() -> None:
    """Find the test events, run the locked study, and save everything."""
    parser = argparse.ArgumentParser(description="Run the final test.")
    parser.add_argument("--rehearse", action="store_true", help="use invented prices and save nothing")
    rehearsal = parser.parse_args().rehearse
    refuse_if_not_allowed(rehearsal)

    counts, headlines = load_news("article_counts"), load_news("headlines")
    prices = pd.read_csv(RAW / "prices_2019_2026.csv", index_col=0, parse_dates=True)
    check_prices(prices, final_test=True)
    trading_days = prices.index[prices.index >= pd.Timestamp(NEWS_START)]
    days = usable_days(counts, trading_days)
    spikes = add_spikes(daily_news(headlines, days, trading_days))
    events = find_events(spikes, trading_days, TUNING_START, TEST_END)

    locked = pd.read_csv(OUTPUTS / "events_2020_2022.csv", parse_dates=["day"])
    rebuilt = events[events["day"] <= pd.Timestamp(TUNING_END)]
    if rebuilt[KEY].to_numpy().tolist() != locked[KEY].to_numpy().tolist():
        raise SystemExit("The 2020 to 2022 events no longer match the locked list. Nothing was measured.")

    row_of = pd.Series(range(len(prices)), index=prices.index)
    events["row"] = events["day"].map(row_of)
    in_test = days.index[days["usable"]]
    in_test = in_test[(in_test >= pd.Timestamp(TEST_START)) & (in_test <= pd.Timestamp(TEST_END))]
    quarters = pd.Series(in_test.to_period("Q").astype(str), index=row_of.loc[in_test].to_numpy())
    reports = earnings_rows(pd.read_csv(RAW / "earnings_dates.csv"), prices.index)

    if rehearsal:
        noise = np.random.default_rng(1).normal(0, 0.01, prices.shape)
        prices = pd.DataFrame(100 * np.cumprod(1 + noise, axis=0), index=prices.index, columns=list(TICKERS))
    returns = daily_returns(prices).reset_index(drop=True)
    draws = {"draws": 200} if rehearsal else {}
    results, checks, too_little_history = run_final_study(returns, list(STOCKS), events, quarters, reports, **draws)

    test_events = events[events["day"] >= pd.Timestamp(TEST_START)].drop(columns="row")
    print(f"{len(in_test)} usable trading days, {len(test_events)} events.")
    print(f"{too_little_history} events could not be measured (too few normal days before them).")
    if rehearsal:
        print("REHEARSAL WITH INVENTED PRICES. Only the counts and problems mean anything.")
        print(results[["measured", "window", "event_type", "events"]].to_string(index=False))
        print(checks.dropna(subset="problem")[["check", "problem"]].to_string(index=False))
        return
    test_events.to_csv(OUTPUTS / "events_2023_2026.csv", index=False)
    in_period = spikes["day"].between(pd.Timestamp(TEST_START), pd.Timestamp(TEST_END))
    columns = ["event_type", "day", "headlines", "sites", "articles", "share", "times_usual"]
    spikes.loc[in_period, columns].to_csv(OUTPUTS / "daily_news_2023_2026.csv", index=False)
    checks.to_csv(OUTPUTS / "final_checks_2023_2026.csv", index=False)
    results.to_csv(RESULTS, index=False)
    print("FINAL TEST")
    print(results.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
