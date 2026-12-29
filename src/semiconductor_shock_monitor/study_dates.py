"""The one place that defines the study dates, and which are off limits before the lock."""

from datetime import date

PRICE_START = date(2019, 1, 2)
NEWS_START = date(2019, 9, 23)
TUNING_START = date(2020, 1, 2)
TUNING_END = date(2022, 12, 15)
TEST_PERIOD_START = date(2023, 1, 1)
TEST_START = date(2023, 1, 3)
TEST_END = date(2026, 11, 30)
LAST_PRICE_DAY = date(2026, 12, 8)  # five trading days after the last possible event, plus one


def is_before_test_period(day: date) -> bool:
    """Return True when a calendar date is safe to use before the lock."""
    return day < TEST_PERIOD_START
