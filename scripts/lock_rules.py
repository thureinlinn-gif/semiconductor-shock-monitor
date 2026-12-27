"""Lock the study rules. Only Linn runs this, and only once."""

from semiconductor_shock_monitor.rules_lock import PHRASE, lock


def main() -> None:
    """Ask for the exact phrase, then save the lock."""
    print("After this, bugs may be fixed but rules may not change. It cannot be undone.")
    try:
        lock(input(f'Type "{PHRASE}" to lock: '))
    except ValueError as problem:
        raise SystemExit(str(problem)) from None
    print("Locked. Now commit and push rules_lock.json.")


if __name__ == "__main__":
    main()
