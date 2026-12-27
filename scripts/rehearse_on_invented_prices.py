"""Run the whole study on INVENTED prices and invented events, to check that it works."""

import numpy as np
import pandas as pd

from semiconductor_shock_monitor.event_study import daily_returns
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices
from semiconductor_shock_monitor.study import run_study

DAYS = 900
FIRST_ROW, LAST_ROW = 140, 890
PLANTED = {"export restriction": -0.03, "military tension": 0.0, "demand news": 0.0}


def invented_study(seed: int, planted: dict[str, float] = PLANTED, draws: int = 1000):
    """Plant a known effect on one type's event days and run the study."""
    random = np.random.default_rng(seed)
    rows = np.arange(FIRST_ROW + 5, LAST_ROW - 10, 9)
    events = pd.DataFrame({"row": rows, "event_type": random.choice(list(planted), len(rows))})
    returns = daily_returns(make_invented_prices(0, event_row=1, days=DAYS, seed=seed))
    for row, event_type in events.itertuples(index=False):
        returns.loc[row, returns.columns != MARKET] += planted[event_type]
    usable = np.arange(FIRST_ROW, LAST_ROW)
    quarters = pd.Series((usable // 63).astype(str), index=usable)
    return run_study(returns, MARKET, events, quarters, draws=draws)


def main() -> None:
    """Print the planted and measured effects."""
    print("INVENTED PRICES - not real market results")
    table, differ = invented_study(seed=1)
    table.insert(0, "planted", pd.Series(PLANTED))
    print(table.round(4).to_string())
    print(f"Do the types differ? p = {differ:.4f}")


if __name__ == "__main__":
    main()
