"""Download the days the eight companies reported earnings, from Yahoo. No email or key needed."""

import pandas as pd
import yfinance as yf

from semiconductor_shock_monitor.prices import STOCKS
from semiconductor_shock_monitor.rules_lock import PROJECT, changed_since_lock

OUTPUT = PROJECT / "data" / "raw" / "earnings_dates.csv"
FIRST, LAST = "2019-12-01", "2026-12-09"


def main() -> None:
    """Save each company's announcement times in New York time. Only dates are kept."""
    changed_since_lock()  # refuses if the rules are not locked
    if OUTPUT.exists():
        print(f"Already saved: {OUTPUT}")
        return
    rows = []
    for ticker in STOCKS:
        times = yf.Ticker(ticker).get_earnings_dates(limit=100).index.tz_convert("America/New_York")
        times = times[(times >= FIRST) & (times < LAST)].drop_duplicates().sort_values()
        longest_gap = max(times[1:] - times[:-1]).days
        if longest_gap > 130:  # companies report about every 91 days
            raise SystemExit(f"{ticker} seems to have a missing report ({longest_gap} days apart).")
        rows += [(ticker, f"{time:%Y-%m-%d %H:%M}") for time in times]
        print(f"{ticker}: {len(times)} reports")
    pd.DataFrame(rows, columns=["ticker", "announced_new_york"]).to_csv(OUTPUT, index=False)


if __name__ == "__main__":
    main()
