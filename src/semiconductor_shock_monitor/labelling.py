"""Pick headlines for hand-labelling, store the answers, and score the keyword rules."""

import html
import re
import time
from pathlib import Path

import pandas as pd

from semiconductor_shock_monitor.keyword_rules import classify, is_about_chips

LABELS_FOLDER = Path(__file__).parents[2] / "labels"
HEADLINES_FILE = LABELS_FOLDER / "headlines_to_label.csv"
RULE_GUESSES_FILE = LABELS_FOLDER / "rule_guesses.csv"
CLAUDE_LABELS_FILE = LABELS_FOLDER / "claude_labels.csv"  # an AI's answers to all 350
HAND_LABELS_FILE = LABELS_FOLDER / "linn_check.csv"  # Linn's own answers to the last 5
FIRST_CHECK_ID = 346  # the order is already mixed up, so the last 5 are a random sample

EVENT_TYPES = (
    "export restriction", "military tension", "supply disruption", "subsidy or policy",
    "demand news",
)
NO_TYPE = "none of these"
NOT_SURE = "not sure"
ANSWERS = (*EVENT_TYPES, "tariff", NO_TYPE, NOT_SURE)

SEED = 20261225  # the same seed always draws the same headlines
PER_TYPE = 50
WITHOUT_TYPE = 100

SAVE_ATTEMPTS = 30
SECONDS_BETWEEN_ATTEMPTS = 0.1
MIN_SECONDS_PER_HEADLINE = 1.0  # a faster answer is a double press, not a decision


def clean_headline(text: str) -> str:
    """Turn web codes such as &amp; into normal characters and tidy the spaces."""
    return " ".join(html.unescape(text).split())


def story_key(headline: str) -> str:
    """Return a short fingerprint, so copies that differ only in their ending count once."""
    return re.sub(r"\W+", "", headline.lower())[:50]


def rule_guess(headline: str) -> str | None:
    """Return the rules' type, NO_TYPE for untyped chip news, or None for everything else."""
    label = classify(headline)
    if label:
        return label.event_type
    return NO_TYPE if is_about_chips(headline) else None


def draw_recheck(headlines: pd.Series, already_labelled: pd.Series) -> pd.DataFrame:
    """Draw new headlines after a rule change: 50 demand news and 50 without a type."""
    unique = headlines.drop_duplicates().map(clean_headline)
    keys = unique.map(story_key)
    unique = unique[~keys.duplicated() & ~keys.isin(already_labelled.map(story_key))]
    table = pd.DataFrame({"headline": unique, "rule_guess": unique.map(rule_guess)})
    groups = [
        table[table["rule_guess"] == guess].sample(PER_TYPE, random_state=SEED)
        for guess in ("demand news", NO_TYPE)
    ]
    mixed = pd.concat(groups).sample(frac=1, random_state=SEED).reset_index(drop=True)
    mixed.insert(0, "id", mixed.index + 1)
    return mixed


def draw_sample(headlines: pd.Series) -> pd.DataFrame:
    """Draw 50 headlines per type and 100 without a type, in mixed-up order."""
    unique = headlines.drop_duplicates().map(clean_headline)
    unique = unique[~unique.map(story_key).duplicated()]
    table = pd.DataFrame({"headline": unique, "rule_guess": unique.map(rule_guess)})
    groups = []
    for guess in (*EVENT_TYPES, NO_TYPE):
        wanted = WITHOUT_TYPE if guess == NO_TYPE else PER_TYPE
        matches = table[table["rule_guess"] == guess]
        if len(matches) < wanted:
            raise ValueError(f"Only {len(matches)} different headlines match '{guess}'.")
        groups.append(matches.sample(wanted, random_state=SEED))
    mixed = pd.concat(groups).sample(frac=1, random_state=SEED).reset_index(drop=True)
    mixed.insert(0, "id", mixed.index + 1)
    return mixed


def load_hand_labels(path: Path = HAND_LABELS_FILE) -> dict[int, str]:
    """Return the saved answers as {headline id: answer}, in the order they were given."""
    if not path.exists():
        return {}
    table = pd.read_csv(path)
    return dict(zip(table["id"].tolist(), table["answer"].tolist()))


def save_hand_labels(labels: dict[int, str], path: Path = HAND_LABELS_FILE) -> None:
    """Save every answer. The old file is replaced only once the new one is complete.

    Windows briefly refuses the swap while another program, such as an editor or virus
    scanner, is reading the file. So try for about three seconds before giving up.
    """
    unfinished = path.with_suffix(".partial")
    pd.DataFrame(labels.items(), columns=["id", "answer"]).to_csv(unfinished, index=False)
    for attempt in range(1, SAVE_ATTEMPTS + 1):
        try:
            unfinished.replace(path)
            return
        except PermissionError:
            if attempt == SAVE_ATTEMPTS:
                raise
            time.sleep(SECONDS_BETWEEN_ATTEMPTS)


def agreement(first: dict[int, str], second: dict[int, str]) -> tuple[int, int]:
    """Return (same answers, headlines compared), leaving out any 'not sure'."""
    pairs = [(first[i], second[i]) for i in first.keys() & second.keys()]
    sure = [pair for pair in pairs if NOT_SURE not in pair]
    return sum(a == b for a, b in sure), len(sure)


def score(rule_guesses: pd.DataFrame, labels: dict[int, str]) -> pd.DataFrame:
    """Compare the rules with the labels. 'Not sure' answers are counted but not scored."""
    table = rule_guesses.assign(answer=rule_guesses["id"].map(labels)).dropna(subset="answer")
    rows = []
    for guess in (*EVENT_TYPES, NO_TYPE):
        answers = table.loc[table["rule_guess"] == guess, "answer"]
        judged = answers[answers != NOT_SURE]
        correct = int((judged == guess).sum())
        percent = 100 * correct / len(judged) if len(judged) else float("nan")
        rows.append((guess, len(judged), correct, percent, len(answers) - len(judged)))
    return pd.DataFrame(rows, columns=["rule_guess", "judged", "correct", "percent", "not_sure"])
