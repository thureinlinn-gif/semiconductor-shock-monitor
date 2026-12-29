"""Download 2019 to 8 Dec 2026 prices in one go, for the final test. Needs the rules lock.

Everything is downloaded again together because adjusted prices shift slightly whenever a
dividend is paid. Joining an old file to a new one would create a false jump.
"""

from datetime import timedelta

import yfinance as yf

from semiconductor_shock_monitor.prices import TICKERS, check_prices
from semiconductor_shock_monitor.rules_lock import PROJECT, changed_since_lock
from semiconductor_shock_monitor.study_dates import LAST_PRICE_DAY, PRICE_START

OUTPUT = PROJECT / "data" / "raw" / "prices_2019_2026.csv"


def main() -> None:
    """Download once, check the table, then save it."""
    changed_since_lock()  # refuses if the rules are not locked
    if OUTPUT.exists():
        print(f"Already saved: {OUTPUT}")
        return
    downloaded = yf.download(
        list(TICKERS), start=PRICE_START.isoformat(),
        end=(LAST_PRICE_DAY + timedelta(days=1)).isoformat(),  # Yahoo leaves out the end date
        auto_adjust=True, progress=False,
    )
    prices = downloaded["Close"][list(TICKERS)]
    check_prices(prices, final_test=True)
    prices.to_csv(OUTPUT)
    print(f"Saved {len(prices)} trading days, {prices.index.min().date()} to {prices.index.max().date()}")


if __name__ == "__main__":
    main()
