"""The full study: pick clean events, measure them, and compare them with random dates.

Before the rules are locked, this may only be run on INVENTED prices.
"""

from math import exp, lgamma, pi, sqrt

import numpy as np
import pandas as pd

from semiconductor_shock_monitor.event_study import MIN_ESTIMATION_DAYS, estimation_rows

SEED = 20261225
DRAWS = 5000
MIN_EVENTS = 10
MIN_DAYS_BETWEEN = 6  # the same type cannot fire again for 5 trading days
MAIN_WINDOW = (-1, 1)
SECOND_WINDOW = (0, 5)


def clean_events(events: pd.DataFrame, window: tuple[int, int]) -> pd.DataFrame:
    """Drop overlapping events. `events` has columns `row` and `event_type`, in date order."""
    rows, types = events["row"].tolist(), events["event_type"].tolist()
    if window == SECOND_WINDOW:
        keep = [
            i for i, row in enumerate(rows)
            if all(abs(row - other) > 5 for j, other in enumerate(rows) if j != i)
        ]
    else:
        keep = []
        for i, row in enumerate(rows):
            if not any(row - rows[j] <= 2 and types[j] != types[i] for j in keep):
                keep.append(i)
    return events.iloc[keep]


def car_by_day(
    returns: pd.DataFrame, market: str, rows: list[int], window: tuple[int, int],
    event_rows: tuple[int, ...], use_alpha: bool = True,
) -> pd.Series:
    """Return the eight-stock average CAR as if each of `rows` were an event day.

    With `use_alpha` off, a stock's usual daily drift is not counted as expected return.
    """
    market_returns = returns[market].to_numpy()
    stocks = returns.drop(columns=market).to_numpy()
    result = {}
    for row in rows:
        normal = estimation_rows(row, tuple(day for day in event_rows if day < row))
        if len(normal) < MIN_ESTIMATION_DAYS:
            raise ValueError(f"Only {len(normal)} normal days before row {row}.")
        if row + window[1] >= len(returns):
            raise ValueError("The event window runs past the data.")
        beta, alpha = np.polyfit(market_returns[normal], stocks[normal], deg=1)
        days = np.arange(row + window[0], row + window[1] + 1)
        expected = alpha * use_alpha + np.outer(market_returns[days], beta)
        result[row] = (stocks[days] - expected).sum(axis=0).mean()
    cars = pd.Series(result, dtype=float)
    if cars.isna().any():
        raise ValueError("A return is missing.")
    return cars


def draw_random_rows(
    per_quarter: dict[str, int], pool: dict[str, np.ndarray], random: np.random.Generator
) -> list[int]:
    """Draw as many random days per quarter as there were events, at least 6 days apart."""
    for _ in range(1000):
        chosen = []
        for quarter, count in per_quarter.items():
            picked = 0
            for row in random.permutation(pool.get(quarter, np.array([], dtype=int))):
                if picked == count:
                    break
                if all(abs(row - other) >= MIN_DAYS_BETWEEN for other in chosen):
                    chosen.append(int(row))
                    picked += 1
            if picked < count:
                break
        else:
            return chosen
    raise ValueError("Could not space out that many random days.")


def placebo_draws(
    event_quarters: pd.Series, quarters: pd.Series, draws: int = DRAWS, seed: int = SEED
) -> np.ndarray:
    """Return one line of random rows per draw. `quarters` gives the quarter of each usable row."""
    random = np.random.default_rng(seed)
    pool = {quarter: rows.to_numpy() for quarter, rows in quarters.index.to_series().groupby(quarters)}
    per_quarter = event_quarters.value_counts(sort=False).to_dict()
    return np.array([draw_random_rows(per_quarter, pool, random) for _ in range(draws)])


def placebo_p_value(real: float, random_averages: np.ndarray) -> float:
    """Return how often random days are at least as far from their own average as the real result."""
    centre = random_averages.mean()
    extreme = np.abs(random_averages - centre) >= abs(real - centre)
    return float((extreme.sum() + 1) / (len(random_averages) + 1))


def holm(p_values: pd.Series) -> pd.Series:
    """Raise p-values to allow for testing several types at once (Holm's method)."""
    ordered = p_values.sort_values()
    steps = ordered * np.arange(len(ordered), 0, -1)
    return steps.cummax().clip(upper=1).reindex(p_values.index)


def t_test_p_value(values: np.ndarray) -> float:
    """Return the two-sided p-value of a standard t-test that the average is zero."""
    count = len(values)
    freedom = count - 1
    t = abs(np.mean(values)) / (np.std(values, ddof=1) / sqrt(count))
    # Area under Student's t curve between 0 and t, added up in small slices.
    x = np.linspace(0, t, 20_001)
    height = exp(lgamma((freedom + 1) / 2) - lgamma(freedom / 2)) / sqrt(freedom * pi)
    curve = height * (1 + x**2 / freedom) ** (-(freedom + 1) / 2)
    return float(max(0.0, 1 - 2 * np.trapezoid(curve, x)))


def types_differ_p_value(
    cars: np.ndarray, types: np.ndarray, draws: int = DRAWS, seed: int = SEED
) -> float:
    """Shuffle the type labels and see how often the averages spread out this much by luck."""
    random = np.random.default_rng(seed)
    codes = pd.factorize(types)[0]
    sizes = np.bincount(codes)

    def spread(order: np.ndarray) -> float:
        averages = np.bincount(order, weights=cars) / sizes
        return float((sizes * (averages - cars.mean()) ** 2).sum())

    real = spread(codes)
    # The tiny margin stops rounding from hiding an exact tie.
    as_large = sum(spread(random.permutation(codes)) >= real - 1e-15 for _ in range(draws))
    return (as_large + 1) / (draws + 1)


def run_study(
    returns: pd.DataFrame, market: str, events: pd.DataFrame, quarters: pd.Series,
    window: tuple[int, int] = MAIN_WINDOW, draws: int = DRAWS, compared_only: str = "demand news",
    use_alpha: bool = True, days_from_events: int = 0, skipped_rows: frozenset[int] = frozenset(),
) -> tuple[pd.DataFrame, float | None]:
    """Return one line per type, and the p-value for whether the geopolitical types differ.

    `days_from_events` draws random days only from days further than that from any event.
    `skipped_rows` leaves a stretch of days, such as the COVID crash, out of the comparison.
    """
    all_event_rows = tuple(events["row"])
    clean = clean_events(events, window)
    clean = clean[~clean["row"].isin(skipped_rows)]
    cars = car_by_day(returns, market, list(quarters.index), window, all_event_rows, use_alpha)
    pool = quarters[~quarters.index.isin(skipped_rows)]
    if days_from_events:
        pool = pool[[min(abs(day - row) for row in all_event_rows) > days_from_events for day in pool.index]]
    lines = []
    for event_type, group in clean.groupby("event_type"):
        rows = group["row"].tolist()
        real = cars.loc[rows].to_numpy()
        line = {"event_type": event_type, "events": len(rows), "average_car": real.mean()}
        if len(rows) >= MIN_EVENTS:
            random_cars = cars.to_numpy()[cars.index.get_indexer(placebo_draws(quarters.loc[rows], pool, draws).ravel())]
            random_cars = random_cars.reshape(draws, len(rows))
            line["size_p"] = placebo_p_value(np.abs(real).mean(), np.abs(random_cars).mean(axis=1))
            if event_type != compared_only:
                line["placebo_p"] = placebo_p_value(real.mean(), random_cars.mean(axis=1))
                line["t_test_p"] = t_test_p_value(real)
        lines.append(line)
    columns = ["events", "average_car", "placebo_p", "holm_p", "t_test_p", "size_p"]
    table = pd.DataFrame(lines).set_index("event_type").reindex(columns=columns)
    tested = table["placebo_p"].dropna()
    table.loc[tested.index, "holm_p"] = holm(tested)

    compared = clean[clean["event_type"].isin(tested.index)]
    differ = None
    if len(tested) >= 2:
        differ = types_differ_p_value(
            cars.loc[compared["row"]].to_numpy(), compared["event_type"].to_numpy(), draws
        )
    return table, differ
