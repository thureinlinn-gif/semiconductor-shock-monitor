"""Show how often the keyword rules agree with the hand labels."""

import pandas as pd

from semiconductor_shock_monitor.labelling import (
    NO_TYPE,
    RULE_GUESSES_FILE,
    load_hand_labels,
    score,
)

TARGET_PERCENT = 80


def main() -> None:
    """Print one line per type, only once every headline has an answer."""
    guesses = pd.read_csv(RULE_GUESSES_FILE)
    labels = load_hand_labels()
    if len(labels) < len(guesses):
        raise SystemExit(f"{len(labels)} of {len(guesses)} labelled. Finish first, so the score cannot sway you.")
    for row in score(guesses, labels).itertuples():
        verdict = "" if row.rule_guess == NO_TYPE else (
            "meets target" if row.percent >= TARGET_PERCENT else "below target"
        )
        print(
            f"{row.rule_guess:20} {row.correct:3} of {row.judged:3} correct "
            f"({row.percent:3.0f}%), {row.not_sure} not sure  {verdict}"
        )


if __name__ == "__main__":
    main()
