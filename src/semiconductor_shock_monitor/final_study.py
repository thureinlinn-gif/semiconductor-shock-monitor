"""Run the locked study on the test period. The locked rule files are used exactly as they are."""

import pandas as pd

from semiconductor_shock_monitor.earnings import run_earnings_check
from semiconductor_shock_monitor.event_study import MIN_ESTIMATION_DAYS, estimation_rows
from semiconductor_shock_monitor.study import DRAWS, MAIN_WINDOW, SECOND_WINDOW, run_study


def rows_with_enough_history(rows: list[int], event_rows: tuple[int, ...]) -> list[int]:
    """Return the rows that have at least 80 normal days before them, as the rules require."""
    return [
        row for row in rows
        if len(estimation_rows(row, tuple(day for day in event_rows if day < row))) >= MIN_ESTIMATION_DAYS
    ]


def run_final_study(
    returns: pd.DataFrame, stocks: list[str], events: pd.DataFrame, quarters: pd.Series,
    reports: dict[str, set[int]], draws: int = DRAWS, market: str = "SPY",
    other_market: str = "RSP", chip_fund: str = "SOXX",
) -> tuple[pd.DataFrame, pd.DataFrame, int]:
    """Return the results, the double-checks, and how many test events lacked enough history.

    `events` includes the earlier 2020 to 2022 events, so their days can be kept out of the
    "normal" days and overlaps are noticed. Only events inside `quarters` are measured.
    """
    event_rows = tuple(events["row"])
    usable = quarters.loc[rows_with_enough_history(list(quarters.index), event_rows)]
    too_little_history = int(events["row"].isin(quarters.index.difference(usable.index)).sum())
    not_measured = frozenset(event_rows) - frozenset(usable.index)
    shared = {"events": events, "quarters": usable, "draws": draws, "skipped_rows": not_measured}

    results = []
    for window in (MAIN_WINDOW, SECOND_WINDOW):
        for name, columns in (("eight stocks", stocks), (f"{chip_fund} chip fund", [chip_fund])):
            table, differ = run_study(returns[[market, *columns]], market, window=window, **shared)
            results.append(table.reset_index().assign(
                measured=name, window=f"{window[0]} to {window[1]}", types_differ_p=differ
            ))

    main = returns[[market, *stocks]]
    versions = {f"without {stock}": (main.drop(columns=stock), market, {}) for stock in stocks}
    versions["no usual drift (alpha = 0)"] = (main, market, {"use_alpha": False})
    versions[f"{other_market} as the market"] = (returns[[other_market, *stocks]], other_market, {})
    versions["random days far from events"] = (main, market, {"days_from_events": 1})
    checks = [pd.DataFrame({
        "check": ["without the COVID crash"],
        "problem": ["Does not apply: February to April 2020 is before the test period."],
    })]
    for name, (data, benchmark, options) in versions.items():
        try:
            table, differ = run_study(data, benchmark, **shared, **options)
            checks.append(table.reset_index().assign(check=name, types_differ_p=differ))
        except ValueError as problem:
            checks.append(pd.DataFrame({"check": [name], "problem": [str(problem)]}))
    name = "each stock left out near its earnings"
    try:
        table = run_earnings_check(main, market, stocks, events, usable, reports, not_measured, draws)
        checks.append(table.assign(check=name))
    except ValueError as problem:
        checks.append(pd.DataFrame({"check": [name], "problem": [str(problem)]}))
    return pd.concat(results, ignore_index=True), pd.concat(checks, ignore_index=True), too_little_history
