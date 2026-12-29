"""Recalculate the final test's main averages without using any of the study code."""

from pathlib import Path

import numpy as np
import pandas as pd

PROJECT = Path(__file__).parents[1]
STOCKS = ["TSM", "NVDA", "ASML", "AMD", "INTC", "MU", "AMAT", "LRCX"]
# How many standard errors make a 95% range, from a t-table, by number of events.
T_TABLE = {41: 2.021, 33: 2.037, 25: 2.064, 20: 2.093, 19: 2.101}


def main() -> None:
    """Print each average beside the saved one, with a 95% range, and stop if they differ."""
    prices = pd.read_csv(PROJECT / "data/raw/prices_2019_2026.csv", index_col=0, parse_dates=True)
    returns = prices.pct_change().to_numpy()
    column = {name: i for i, name in enumerate(prices.columns)}
    files = [PROJECT / f"outputs/events_{years}.csv"
             for years in ("2020_2022", "late_december_2022", "2023_2026")]
    events = pd.concat([pd.read_csv(file, parse_dates=["day"]) for file in files])
    rows = prices.index.get_indexer(events["day"]).tolist()

    kept = []  # an event is dropped if a different type was kept within the last 2 trading days
    for row, kind in zip(rows, events["event_type"]):
        if not any(row - other <= 2 and kind != other_kind for other, other_kind in kept):
            kept.append((row, kind))

    results = []
    for row, kind in kept:
        if prices.index[row].year < 2023:
            continue
        normal = [day for day in range(row - 130, row - 10) if day not in rows]
        market = returns[normal, column["SPY"]]
        lines = np.column_stack([np.ones(len(market)), market])
        moves = []
        for stock in STOCKS:
            alpha, beta = np.linalg.lstsq(lines, returns[normal, column[stock]], rcond=None)[0]
            moves.append(sum(
                returns[day, column[stock]] - alpha - beta * returns[day, column["SPY"]]
                for day in (row - 1, row, row + 1)
            ))
        results.append((kind, np.mean(moves)))

    saved = pd.read_csv(PROJECT / "outputs/final_results_2023_2026.csv")
    saved = saved[(saved["measured"] == "eight stocks") & (saved["window"] == "-1 to 1")]
    saved = saved.set_index("event_type")
    for kind, cars in pd.DataFrame(results, columns=["kind", "car"]).groupby("kind")["car"]:
        average, expected = cars.mean(), saved.loc[kind, "average_car"]
        half = T_TABLE[len(cars)] * cars.std() / len(cars) ** 0.5
        print(f"{kind}: {len(cars)} events, {average:+.2%} (saved {expected:+.2%}), "
              f"95% range {average - half:+.1%} to {average + half:+.1%}")
        if len(cars) != saved.loc[kind, "events"] or abs(average - expected) > 1e-9:
            raise SystemExit("This does not match the saved result.")
    print("All five match.")


if __name__ == "__main__":
    main()
