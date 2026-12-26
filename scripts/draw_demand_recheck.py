"""Draw 100 new headlines to test the changed demand news rule. Uses no prices."""

import pandas as pd

from semiconductor_shock_monitor.labelling import HEADLINES_FILE, LABELS_FOLDER, draw_recheck
from semiconductor_shock_monitor.study_dates import TUNING_END, TUNING_START

NEWS_FOLDER = LABELS_FOLDER.parent / "data" / "raw" / "gdelt"
RECHECK_HEADLINES_FILE = LABELS_FOLDER / "recheck_headlines.csv"
RECHECK_GUESSES_FILE = LABELS_FOLDER / "recheck_rule_guesses.csv"


def main() -> None:
    """Draw the sample once, leaving out every story labelled in the first round."""
    if RECHECK_HEADLINES_FILE.exists():
        raise SystemExit("These headlines were already drawn, so they were not redrawn.")
    news = pd.concat(
        pd.read_csv(NEWS_FOLDER / f"headlines_{year}.csv.gz", usecols=["seen_at_utc", "headline"])
        for year in range(TUNING_START.year, TUNING_END.year + 1)
    )
    day = news["seen_at_utc"] // 1_000_000
    news = news[day.between(int(f"{TUNING_START:%Y%m%d}"), int(f"{TUNING_END:%Y%m%d}"))]
    sample = draw_recheck(news["headline"], pd.read_csv(HEADLINES_FILE)["headline"])
    sample[["id", "headline"]].to_csv(RECHECK_HEADLINES_FILE, index=False)
    sample[["id", "rule_guess"]].to_csv(RECHECK_GUESSES_FILE, index=False)
    print(f"Drew {len(sample)} new headlines.")


if __name__ == "__main__":
    main()
