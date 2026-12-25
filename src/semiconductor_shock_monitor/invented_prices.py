"""INVENTED prices for testing the maths. Nothing here comes from a real market."""

import numpy as np
import pandas as pd

MARKET = "INVENTED_MARKET"
STOCK_COUNT = 8


def make_invented_prices(
    shock: float, event_row: int = 200, days: int = 260, noise: float = 0.01, seed: int = 20261225
) -> pd.DataFrame:
    """Return invented prices for one market and eight stocks.

    Each stock follows the market by its own beta, plus random noise.
    `shock` (such as -0.05) is added to every stock's return on the event day only.
    """
    random = np.random.default_rng(seed)
    market = random.normal(0.0004, 0.01, days)
    betas = np.linspace(0.8, 1.9, STOCK_COUNT)
    stocks = 0.0003 + np.outer(market, betas) + random.normal(0, noise, (days, STOCK_COUNT))
    stocks[event_row] += shock

    returns = np.column_stack([market, stocks])
    returns[0] = 0  # everything starts at $100
    names = [MARKET] + [f"INVENTED_{number}" for number in range(1, STOCK_COUNT + 1)]
    return pd.DataFrame(100 * np.cumprod(1 + returns, axis=0), columns=names)
