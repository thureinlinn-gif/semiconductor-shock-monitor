"""Score the keyword rules against Claude's labels, and check those labels against Linn's."""

import pandas as pd

from semiconductor_shock_monitor.labelling import (
    CLAUDE_LABELS_FILE,
    FIRST_CHECK_ID,
    NO_TYPE,
    RULE_GUESSES_FILE,
    agreement,
    load_hand_labels,
    score,
)

TARGET_PERCENT = 80


def main() -> None:
    """Print one line per type, then how often Linn and Claude agree."""
    guesses = pd.read_csv(RULE_GUESSES_FILE)
    claude = load_hand_labels(CLAUDE_LABELS_FILE)
    print("Keyword rules against Claude's labels (AI labels, not human ones):")
    for row in score(guesses, claude).itertuples():
        verdict = "" if row.rule_guess == NO_TYPE else (
            "meets target" if row.percent >= TARGET_PERCENT else "below target"
        )
        print(
            f"{row.rule_guess:20} {row.correct:3} of {row.judged:3} correct "
            f"({row.percent:3.0f}%), {row.not_sure} not sure  {verdict}"
        )

    linn = {i: answer for i, answer in load_hand_labels().items() if i >= FIRST_CHECK_ID}
    needed = int((guesses["id"] >= FIRST_CHECK_ID).sum())
    if len(linn) < needed:
        print(f"\nLinn's check: {len(linn)} of {needed} done, so agreement is not shown yet.")
        return
    same, compared = agreement(linn, claude)
    print(f"\nLinn and Claude gave the same answer on {same} of {compared} headlines.")
    print("This is a very small check, so it is a hint and not proof.")


if __name__ == "__main__":
    main()
