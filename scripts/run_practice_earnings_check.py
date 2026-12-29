"""Finish the practice double-checks: leave out each stock near its earnings, 2020 to 2022 only."""

import pandas as pd

from semiconductor_shock_monitor.earnings import earnings_rows, run_earnings_check
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.prices import STOCKS, check_prices
from semiconductor_shock_monitor.rules_lock import PROJECT, changed_since_lock


def main() -> None:
    """Save the check beside the other practice results."""
    changed_since_lock()  # refuses if the rules are not locked
    prices = pd.read_csv(PROJECT / "data/raw/prices_2019_2022.csv", index_col=0, parse_dates=True)
    check_prices(prices)
    row_of = pd.Series(range(len(prices)), index=prices.index)
    events = pd.read_csv(PROJECT / "outputs/events_2020_2022.csv", parse_dates=["day"])
    events["row"] = events["day"].map(row_of)
    news = pd.read_csv(PROJECT / "outputs/daily_news_2020_2022.csv", parse_dates=["day"])
    usable = pd.DatetimeIndex(sorted(news["day"].unique()))
    quarters = pd.Series(usable.to_period("Q").astype(str), index=row_of.loc[usable].to_numpy())
    earnings = pd.read_csv(PROJECT / "data/raw/earnings_dates.csv")
    earnings = earnings[earnings["announced_new_york"] < "2022-12-31"]
    returns = daily_returns(prices).reset_index(drop=True)[["SPY", *STOCKS]]
    table = run_earnings_check(
        returns, "SPY", list(STOCKS), events, quarters, earnings_rows(earnings, prices.index)
    )
    table.to_csv(PROJECT / "outputs/practice_earnings_check_2020_2022.csv", index=False)
    print("PRACTICE YEARS ONLY")
    print(table.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
