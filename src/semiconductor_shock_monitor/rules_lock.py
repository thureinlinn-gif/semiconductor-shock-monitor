"""Record when the rules were locked, and notice if a rule file changes afterwards."""

import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

PROJECT = Path(__file__).parents[2]
LOCK_FILE = PROJECT / "rules_lock.json"
PHRASE = "the rules are locked"
RULE_FILES = (
    "study-design.md",
    "outputs/events_2020_2022.csv",
    *(
        f"src/semiconductor_shock_monitor/{name}.py"
        for name in ("keyword_rules", "labelling", "news_events", "event_study", "study", "checks")
    ),
)


def fingerprint(path: Path) -> str:
    """Return a short code that changes if the file's text changes. Line endings do not count."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def lock(phrase: str, project: Path = PROJECT, lock_file: Path = LOCK_FILE) -> None:
    """Save the time and the fingerprint of every rule file. This can be done only once."""
    if phrase.strip().lower().rstrip(".") != PHRASE:
        raise ValueError("Not locked: the phrase did not match.")
    if lock_file.exists():
        raise ValueError("The rules are already locked.")
    record = {
        "locked_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "files": {name: fingerprint(project / name) for name in RULE_FILES},
    }
    lock_file.write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def changed_since_lock(project: Path = PROJECT, lock_file: Path = LOCK_FILE) -> list[str]:
    """Return the rule files that changed after the lock. Refuse if there is no lock."""
    if not lock_file.exists():
        raise PermissionError("The rules are not locked, so real results may not be calculated.")
    saved = json.loads(lock_file.read_text(encoding="utf-8"))["files"]
    return [name for name, code in saved.items() if fingerprint(project / name) != code]
