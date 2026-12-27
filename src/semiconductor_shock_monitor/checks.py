"""The double-checks fixed in study-design.md. Each reruns the study with one thing changed."""

import pandas as pd

from semiconductor_shock_monitor.study import DRAWS, MAIN_WINDOW, run_study


def run_checks(
    returns: pd.DataFrame, market: str, stocks: list[str], events: pd.DataFrame,
    quarters: pd.Series, crash_rows: frozenset[int], other_market: str | None = None,
    window: tuple[int, int] = MAIN_WINDOW, draws: int = DRAWS,
) -> pd.DataFrame:
    """Return every check's result, one line per check and event type.

    The earnings check is not here yet, because it needs earnings dates.
    A check with too few random days to choose from is reported, not hidden.
    """
    main = returns[[market, *stocks]]
    versions = {"main result": (main, market, {})}
    for stock in stocks:
        versions[f"without {stock}"] = (main.drop(columns=stock), market, {})
    versions["without the COVID crash"] = (main, market, {"skipped_rows": crash_rows})
    versions["no usual drift (alpha = 0)"] = (main, market, {"use_alpha": False})
    if other_market:
        versions[f"{other_market} as the market"] = (returns[[other_market, *stocks]], other_market, {})
    versions["random days far from events"] = (main, market, {"days_from_events": 1})

    tables = []
    for name, (data, benchmark, options) in versions.items():
        try:
            table, differ = run_study(data, benchmark, events, quarters, window, draws, **options)
        except ValueError as problem:
            tables.append(pd.DataFrame({"check": [name], "problem": [str(problem)]}))
            continue
        tables.append(table.reset_index().assign(check=name, types_differ_p=differ))
    result = pd.concat(tables, ignore_index=True)
    return result[["check", *result.columns.drop("check")]]
