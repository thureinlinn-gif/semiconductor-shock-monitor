"""Draw 350 headlines from the tuning period for hand-labelling. Uses no prices."""

import pandas as pd

from semiconductor_shock_monitor.labelling import (
    CLAUDE_LABELS_FILE,
    HAND_LABELS_FILE,
    HEADLINES_FILE,
    LABELS_FOLDER,
    RULE_GUESSES_FILE,
    draw_sample,
)
from semiconductor_shock_monitor.study_dates import TUNING_END, TUNING_START

NEWS_FOLDER = LABELS_FOLDER.parent / "data" / "raw" / "gdelt"


def main() -> None:
    """Draw the sample, unless labelling has already started."""
    if HAND_LABELS_FILE.exists() or CLAUDE_LABELS_FILE.exists():
        raise SystemExit("Labelling has already started, so the headlines were not redrawn.")
    years = range(TUNING_START.year, TUNING_END.year + 1)
    news = pd.concat(
        pd.read_csv(NEWS_FOLDER / f"headlines_{year}.csv.gz", usecols=["seen_at_utc", "headline"])
        for year in years
    )
    day = news["seen_at_utc"] // 1_000_000  # 20220802214500 becomes 20220802
    news = news[day.between(int(f"{TUNING_START:%Y%m%d}"), int(f"{TUNING_END:%Y%m%d}"))]
    sample = draw_sample(news["headline"])
    LABELS_FOLDER.mkdir(exist_ok=True)
    sample[["id", "headline"]].to_csv(HEADLINES_FILE, index=False)
    sample[["id", "rule_guess"]].to_csv(RULE_GUESSES_FILE, index=False)
    print(f"Drew {len(sample)} headlines. Do not open {RULE_GUESSES_FILE.name} before labelling.")


if __name__ == "__main__":
    main()
