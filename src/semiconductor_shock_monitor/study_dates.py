"""The one place that defines which dates may be used before the rules are locked."""

from datetime import date

PRICE_START = date(2019, 1, 2)
NEWS_START = date(2019, 9, 23)
TEST_PERIOD_START = date(2023, 1, 1)


def is_before_test_period(day: date) -> bool:
    """Return True when a calendar date is safe to use before the lock."""
    return day < TEST_PERIOD_START
