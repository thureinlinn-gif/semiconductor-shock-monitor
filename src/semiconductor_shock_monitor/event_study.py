"""Event-study maths: how far did stocks move beyond what the market explains?

Days are counted by row position. Day 0 is the event day, day -1 the row before it.
"""

import numpy as np
import pandas as pd

ESTIMATION_FIRST_DAY = -130
ESTIMATION_LAST_DAY = -11
MIN_ESTIMATION_DAYS = 80


def daily_returns(prices: pd.DataFrame) -> pd.DataFrame:
    """Return the fractional change from each day to the next (-0.05 means -5%)."""
    return prices.pct_change(fill_method=None)


def estimation_rows(event_row: int, earlier_event_rows: tuple[int, ...] = ()) -> list[int]:
    """Return the rows used to learn normal behaviour.

    Days within one trading day of an earlier event are left out, because they are not normal.
    """
    first = event_row + ESTIMATION_FIRST_DAY
    last = event_row + ESTIMATION_LAST_DAY
    if first < 0:
        raise ValueError("Not enough history before the event.")
    return [
        row
        for row in range(first, last + 1)
        if all(abs(row - earlier) > 1 for earlier in earlier_event_rows)
    ]


def fit_market_model(stock: pd.Series, market: pd.Series) -> tuple[float, float]:
    """Fit stock return = alpha + beta * market return, and return (alpha, beta)."""
    pairs = pd.DataFrame({"stock": stock, "market": market}).dropna()
    if len(pairs) < MIN_ESTIMATION_DAYS:
        raise ValueError(f"Need {MIN_ESTIMATION_DAYS} usable days, found {len(pairs)}.")
    beta, alpha = np.polyfit(pairs["market"], pairs["stock"], deg=1)
    return float(alpha), float(beta)


def abnormal_returns(
    returns: pd.DataFrame,
    market: str,
    event_row: int,
    window: tuple[int, int],
    earlier_event_rows: tuple[int, ...] = (),
) -> pd.DataFrame:
    """Return actual minus expected return, by day (rows) and stock (columns)."""
    first, last = event_row + window[0], event_row + window[1]
    if first < 0 or last >= len(returns):
        raise ValueError("The event window runs past the data.")

    normal = returns.iloc[estimation_rows(event_row, earlier_event_rows)]
    event = returns.iloc[first : last + 1]
    if event.isna().any().any():
        raise ValueError("A return is missing inside the event window.")

    result = {}
    for stock in returns.columns.drop(market):
        alpha, beta = fit_market_model(normal[stock], normal[market])
        result[stock] = event[stock] - (alpha + beta * event[market])
    table = pd.DataFrame(result)
    table.index = pd.RangeIndex(window[0], window[1] + 1, name="day")
    return table


def average_car(abnormal: pd.DataFrame) -> float:
    """Add up each stock's abnormal returns, then average the stocks equally."""
    return float(abnormal.sum().mean())
