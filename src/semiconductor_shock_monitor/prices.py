"""Rules for the daily price table: which tickers, which dates, and is it usable?"""

import pandas as pd

from semiconductor_shock_monitor.study_dates import PRICE_START, is_before_test_period

STOCKS = ("TSM", "NVDA", "ASML", "AMD", "INTC", "MU", "AMAT", "LRCX")
FUNDS = ("SPY", "SOXX", "RSP")
TICKERS = STOCKS + FUNDS


def check_prices(prices: pd.DataFrame) -> None:
    """Raise ValueError if the table is incomplete or includes a test-period date."""
    if prices.empty:
        raise ValueError("The price table is empty.")
    if not is_before_test_period(prices.index.max().date()):
        raise ValueError("The price table contains dates from the locked test period.")
    if prices.index.min().date() < PRICE_START:
        raise ValueError("The price table starts too early.")
    if set(prices.columns) != set(TICKERS):
        raise ValueError("The price table has missing or unexpected tickers.")
    if not prices.index.is_unique or not prices.index.is_monotonic_increasing:
        raise ValueError("Dates must be in order with no repeats.")
    if prices.isna().any().any() or (prices <= 0).any().any():
        raise ValueError("A price is missing, zero or negative.")
