"""Build the 2020 to 2022 event list from the saved headlines. Reads trading dates, not prices."""

import pandas as pd

from semiconductor_shock_monitor.labelling import LABELS_FOLDER
from semiconductor_shock_monitor.news_events import add_spikes, daily_news, find_events, usable_days
from semiconductor_shock_monitor.study_dates import NEWS_START, TUNING_END, TUNING_START

PROJECT = LABELS_FOLDER.parent
NEWS_FOLDER = PROJECT / "data" / "raw" / "gdelt"
YEARS = range(NEWS_START.year, TUNING_END.year + 1)


def load(name: str) -> pd.DataFrame:
    """Join the yearly files of one kind."""
    return pd.concat((pd.read_csv(NEWS_FOLDER / f"{name}_{y}.csv.gz") for y in YEARS), ignore_index=True)


def main() -> None:
    """Save the daily news levels and the event list."""
    dates = pd.read_csv(PROJECT / "data" / "raw" / "prices_2019_2022.csv", usecols=[0]).iloc[:, 0]
    trading_days = pd.DatetimeIndex(sorted(pd.to_datetime(dates).unique()))
    trading_days = trading_days[trading_days >= pd.Timestamp(NEWS_START)]
    days = usable_days(load("article_counts"), trading_days)
    spikes = add_spikes(daily_news(load("headlines"), days, trading_days))
    events = find_events(spikes, trading_days, TUNING_START, TUNING_END)

    in_study = spikes["day"].between(pd.Timestamp(TUNING_START), pd.Timestamp(TUNING_END))
    columns = ["event_type", "day", "headlines", "sites", "articles", "share", "times_usual"]
    spikes.loc[in_study, columns].to_csv(PROJECT / "outputs" / "daily_news_2020_2022.csv", index=False)
    events.to_csv(PROJECT / "outputs" / "events_2020_2022.csv", index=False)
    print(f"{int((~days['usable']).sum())} trading days left out because of missing news.")
    print(events.groupby(["event_type", "easing"]).size().to_string())


if __name__ == "__main__":
    main()
