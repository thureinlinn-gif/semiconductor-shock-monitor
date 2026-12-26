"""Turn bursts of headlines into dated events. Uses trading dates, but never prices."""

import pandas as pd

from semiconductor_shock_monitor.keyword_rules import classify
from semiconductor_shock_monitor.labelling import EVENT_TYPES, clean_headline, story_key

BATCH = pd.Timedelta("15min")  # GDELT publishes every 15 minutes
MAX_MISSING_SHARE = 0.5
DAYS_SKIPPED_AFTER_GAP = 5
MEDIAN_DAYS = 60
SPIKE_MULTIPLE = 3
MIN_SITES = 10
QUIET_DAYS_AFTER_EVENT = 5


def market_closes(trading_days: pd.DatetimeIndex) -> pd.DatetimeIndex:
    """Return 4 pm New York time on each trading day, as UTC. Early closes are ignored."""
    return (trading_days + pd.Timedelta(hours=16)).tz_localize("America/New_York").tz_convert("UTC")


def news_day(seen_at_utc: pd.Series, trading_days: pd.DatetimeIndex) -> pd.Series:
    """Give each article its trading day: news after a close belongs to the next one."""
    seen = pd.to_datetime(seen_at_utc.astype(str), format="%Y%m%d%H%M%S", utc=True)
    position = market_closes(trading_days).searchsorted(seen, side="left")
    # Before the first close or after the last one, there is no full day to belong to.
    inside = (position > 0) & (position < len(trading_days))
    days = trading_days[position.clip(max=len(trading_days) - 1)]
    return pd.Series(days, index=seen_at_utc.index).where(inside)


def usable_days(counts: pd.DataFrame, trading_days: pd.DatetimeIndex) -> pd.DataFrame:
    """Return total articles per trading day, and whether the news data is complete enough."""
    grouped = counts.groupby(news_day(counts["seen_at_utc"], trading_days))["english_articles"]
    table = grouped.agg(articles="sum", batches="size").reindex(trading_days[1:], fill_value=0)
    closes = market_closes(trading_days)
    expected = (closes[1:] - closes[:-1]) / BATCH
    bad = 1 - table["batches"] / expected >= MAX_MISSING_SHARE
    skipped = bad.astype(int).rolling(DAYS_SKIPPED_AFTER_GAP + 1, min_periods=1).max() > 0
    return pd.DataFrame({"articles": table["articles"], "usable": ~skipped})


def daily_news(headlines: pd.DataFrame, days: pd.DataFrame, trading_days: pd.DatetimeIndex) -> pd.DataFrame:
    """Return one row per type and trading day: different headlines, sites and share of all news."""
    news = headlines.assign(day=news_day(headlines["seen_at_utc"], trading_days)).dropna(subset="day")
    labels = {text: classify(clean_headline(text)) for text in news["headline"].unique()}
    label = news["headline"].map(labels)
    news = news[label.notna()].assign(
        event_type=label.map(lambda x: x.event_type if x else None),
        easing=label.map(lambda x: bool(x and x.easing)),
        story=news["headline"].map(lambda text: story_key(clean_headline(text))),
    )
    keys = ["event_type", "day"]
    stories = news.drop_duplicates([*keys, "story"]).groupby(keys)
    table = pd.DataFrame({
        "headlines": stories.size(),
        "easing_share": stories["easing"].mean(),
        "sites": news.groupby(keys)["site"].nunique(),
    })
    # The headline carried by the most sites stands in for the day.
    copies = news.groupby([*keys, "story"]).agg(copies=("site", "nunique"), headline=("headline", "first"))
    top = copies.sort_values("copies", ascending=False, kind="stable").groupby(level=[0, 1]).first()
    table["top_headline"] = top["headline"].map(clean_headline)
    every = pd.MultiIndex.from_product([EVENT_TYPES, days.index], names=keys)
    table = table.reindex(every).fillna({"headlines": 0, "sites": 0, "easing_share": 0, "top_headline": ""})
    table = table.reset_index().merge(days, left_on="day", right_index=True)
    table["share"] = (table["headlines"] / table["articles"]).where(table["usable"])
    return table.sort_values(keys, ignore_index=True)


def usual_share(shares: pd.Series) -> float | None:
    """Return the median, or the smallest nonzero share if the median is zero."""
    median = shares.median()
    if median > 0:
        return median
    nonzero = shares[shares > 0]
    return nonzero.min() if len(nonzero) else None


def add_spikes(daily: pd.DataFrame) -> pd.DataFrame:
    """Compare each usable day with the 60 usable days before it, for each type."""
    parts = []
    for _, one_type in daily[daily["usable"]].groupby("event_type"):
        one_type = one_type.sort_values("day")
        multiples = []
        for i, share in enumerate(one_type["share"]):
            if i < MEDIAN_DAYS:
                multiples.append(float("nan"))
                continue
            usual = usual_share(one_type["share"].iloc[i - MEDIAN_DAYS : i])
            multiples.append(share / usual if usual else float("inf") if share > 0 else 0.0)
        parts.append(one_type.assign(times_usual=multiples))
    table = pd.concat(parts)
    table["spike"] = (table["times_usual"] >= SPIKE_MULTIPLE) & (table["sites"] >= MIN_SITES)
    return table


def find_events(spikes: pd.DataFrame, trading_days: pd.DatetimeIndex, start, end) -> pd.DataFrame:
    """Pick at most one event per day, with a quiet time after each event of the same type."""
    position = {day: i for i, day in enumerate(trading_days)}
    last_event = {}
    chosen = []
    found = spikes[spikes["spike"]].sort_values(["day", "times_usual"], ascending=[True, False])
    for day, candidates in found.groupby("day"):
        for row in candidates.itertuples():
            previous = last_event.get(row.event_type)
            if previous is None or position[day] - previous > QUIET_DAYS_AFTER_EVENT:
                last_event[row.event_type] = position[day]
                chosen.append(row.Index)
                break
    events = spikes.loc[chosen]
    events = events[events["day"].between(pd.Timestamp(start), pd.Timestamp(end))]
    events = events.assign(easing=events["easing_share"] > 0.5)
    columns = ["day", "event_type", "easing", "times_usual", "headlines", "sites", "top_headline"]
    return events[columns].reset_index(drop=True)
