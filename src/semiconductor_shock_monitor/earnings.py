"""The earnings check: leave out a stock when its own earnings fall inside the event window."""

import numpy as np
import pandas as pd

from semiconductor_shock_monitor.study import (
    DRAWS, MAIN_WINDOW, MIN_EVENTS, car_by_day, clean_events, holm, placebo_draws, placebo_p_value,
)


def earnings_rows(earnings: pd.DataFrame, trading_days: pd.DatetimeIndex) -> dict[str, set[int]]:
    """Return each stock's earnings rows: the day announced and the first day prices could react.

    News after the 4 pm close can only move prices on the next trading day.
    """
    result = {}
    for ticker, times in earnings.groupby("ticker")["announced_new_york"]:
        times = pd.to_datetime(times)
        announced = trading_days.searchsorted(times.dt.normalize(), side="left")
        reacted = trading_days.searchsorted(times.dt.normalize(), side="right")
        reacted = np.where(times.dt.hour >= 16, reacted, announced)
        result[ticker] = {int(row) for row in (*announced, *reacted)}
    return result


def run_earnings_check(
    returns: pd.DataFrame, market: str, stocks: list[str], events: pd.DataFrame, quarters: pd.Series,
    reports: dict[str, set[int]], skipped_rows: frozenset[int] = frozenset(), draws: int = DRAWS,
) -> pd.DataFrame:
    """Repeat the main test with each stock left out around its own earnings.

    The same is done on random days, so real and random days are treated alike.
    """
    first, last = MAIN_WINDOW
    rows = list(quarters.index)
    all_event_rows = tuple(events["row"])
    cars = pd.DataFrame({
        stock: car_by_day(returns[[market, stock]], market, rows, MAIN_WINDOW, all_event_rows)
        for stock in stocks
    })
    near_earnings = pd.DataFrame({
        stock: [not reports[stock].isdisjoint(range(row + first, row + last + 1)) for row in rows]
        for stock in stocks
    }, index=rows)
    average = cars.mask(near_earnings).mean(axis=1).dropna()

    clean = clean_events(events, MAIN_WINDOW)
    clean = clean[clean["row"].isin(average.index) & ~clean["row"].isin(skipped_rows)]
    pool = quarters.loc[average.index]
    pool = pool[~pool.index.isin(skipped_rows)]
    lines = []
    for event_type, group in clean.groupby("event_type"):
        event_rows = group["row"].tolist()
        real = average.loc[event_rows]
        line = {"event_type": event_type, "events": len(real), "average_car": real.mean(), "placebo_p": np.nan}
        if len(real) >= MIN_EVENTS and event_type != "demand news":
            chosen = placebo_draws(quarters.loc[event_rows], pool, draws)
            random_cars = average.to_numpy()[average.index.get_indexer(chosen.ravel())].reshape(chosen.shape)
            line["placebo_p"] = placebo_p_value(real.mean(), random_cars.mean(axis=1))
        lines.append(line)
    table = pd.DataFrame(lines)
    tested = table["placebo_p"].dropna()
    table["holm_p"] = holm(tested).reindex(table.index)
    return table
