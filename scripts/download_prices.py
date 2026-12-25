"""Download daily adjusted closing prices for 2019 to 2022 only, and save them locally."""

from pathlib import Path

import yfinance as yf

from semiconductor_shock_monitor.prices import TICKERS, check_prices
from semiconductor_shock_monitor.study_dates import PRICE_START, TEST_PERIOD_START

OUTPUT = Path(__file__).parents[1] / "data" / "raw" / "prices_2019_2022.csv"


def main() -> None:
    """Download once, check the table, then save it. A saved file is never replaced."""
    if OUTPUT.exists():
        print(f"Already saved: {OUTPUT}. Delete it first to download again.")
        return

    # Yahoo leaves out the end date itself, so the last possible day is 31 Dec 2022.
    downloaded = yf.download(
        list(TICKERS),
        start=PRICE_START.isoformat(),
        end=TEST_PERIOD_START.isoformat(),
        auto_adjust=True,
        progress=False,
    )
    prices = downloaded["Close"][list(TICKERS)]
    check_prices(prices)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prices.to_csv(OUTPUT)
    print(f"Saved {len(prices)} trading days and {len(prices.columns)} tickers to {OUTPUT}")
    print(f"First day {prices.index.min().date()}, last day {prices.index.max().date()}")


if __name__ == "__main__":
    main()
