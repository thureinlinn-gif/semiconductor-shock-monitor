"""Practice run on real 2020 to 2022 prices. Refuses to start until the rules are locked."""

import pandas as pd

from semiconductor_shock_monitor.checks import run_checks
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.rules_lock import PROJECT, changed_since_lock
from semiconductor_shock_monitor.study import MAIN_WINDOW, SECOND_WINDOW, run_study

STOCKS = ["TSM", "NVDA", "ASML", "AMD", "INTC", "MU", "AMAT", "LRCX"]
COVID_CRASH = ("2020-02-01", "2020-04-30")


def main() -> None:
    """Save the main result, the second result, the chip fund and the double-checks."""
    try:
        changed = changed_since_lock()
    except PermissionError as problem:
        raise SystemExit(str(problem)) from None
    if changed:
        print("WARNING, changed since the lock (log the reason):", ", ".join(changed))

    prices = pd.read_csv(PROJECT / "data/raw/prices_2019_2022.csv", index_col=0, parse_dates=True)
    row_of = pd.Series(range(len(prices)), index=prices.index)
    returns = daily_returns(prices).reset_index(drop=True)
    events = pd.read_csv(PROJECT / "outputs/events_2020_2022.csv", parse_dates=["day"])
    events["row"] = events["day"].map(row_of)
    news = pd.read_csv(PROJECT / "outputs/daily_news_2020_2022.csv", parse_dates=["day"])
    usable = pd.DatetimeIndex(sorted(news["day"].unique()))
    quarters = pd.Series(usable.to_period("Q").astype(str), index=row_of.loc[usable].to_numpy())
    crash = frozenset(row_of.loc[COVID_CRASH[0] : COVID_CRASH[1]])

    results = []
    for window in (MAIN_WINDOW, SECOND_WINDOW):
        for name, columns in (("eight stocks", STOCKS), ("SOXX chip fund", ["SOXX"])):
            table, differ = run_study(returns[["SPY", *columns]], "SPY", events, quarters, window)
            results.append(table.reset_index().assign(
                measured=name, window=f"{window[0]} to {window[1]}", types_differ_p=differ
            ))
    outputs = PROJECT / "outputs"
    pd.concat(results).to_csv(outputs / "practice_results_2020_2022.csv", index=False)
    checks = run_checks(returns, "SPY", STOCKS, events, quarters, crash, other_market="RSP")
    checks.to_csv(outputs / "practice_checks_2020_2022.csv", index=False)
    print("PRACTICE RUN on the tuning period. This is not the final result.")
    print(pd.concat(results).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
