"""Run the study with the real event dates but INVENTED prices, to find problems before the lock."""

import numpy as np
import pandas as pd

from semiconductor_shock_monitor.checks import run_checks
from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices
from semiconductor_shock_monitor.rules_lock import PROJECT
from semiconductor_shock_monitor.study import MAIN_WINDOW, SECOND_WINDOW


def main() -> None:
    """Print, for each check, how many events it could use and any problem."""
    # Only the date column is read. Real prices are not loaded.
    dates = pd.read_csv(PROJECT / "data/raw/prices_2019_2022.csv", usecols=[0], parse_dates=[0]).iloc[:, 0]
    row_of = pd.Series(range(len(dates)), index=dates)
    events = pd.read_csv(PROJECT / "outputs/events_2020_2022.csv", parse_dates=["day"])
    events["row"] = events["day"].map(row_of)
    news = pd.read_csv(PROJECT / "outputs/daily_news_2020_2022.csv", parse_dates=["day"])
    usable = pd.DatetimeIndex(sorted(news["day"].unique()))
    quarters = pd.Series(usable.to_period("Q").astype(str), index=row_of.loc[usable].to_numpy())
    crash = frozenset(row_of.loc["2020-02-01":"2020-04-30"])

    returns = daily_returns(make_invented_prices(0, event_row=1, days=len(dates)))
    stocks = [name for name in returns if name != MARKET]
    far = [min(abs(day - row) for row in events["row"]) for day in quarters.index]
    print("INVENTED PRICES - the results mean nothing, only the event counts and problems matter")
    for limit in (1, 2, 3, 5):
        print(f"usable days more than {limit} from any event: {int((np.array(far) > limit).sum())} of {len(far)}")
    for window in (MAIN_WINDOW, SECOND_WINDOW):
        result = run_checks(returns, MARKET, stocks, events, quarters, crash, window=window, draws=200)
        for column in ("event_type", "events", "problem"):
            if column not in result:
                result[column] = np.nan
        counts = result.dropna(subset="event_type").pivot(index="check", columns="event_type", values="events")
        print(f"\nwindow {window}\n{counts.astype(int).to_string()}")
        print(result.dropna(subset="problem")[["check", "problem"]].to_string(index=False))


if __name__ == "__main__":
    main()
