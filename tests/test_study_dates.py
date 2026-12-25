from datetime import date

from semiconductor_shock_monitor.study_dates import is_before_test_period


def test_only_dates_before_2023_are_allowed():
    assert is_before_test_period(date(2022, 12, 31))
    assert not is_before_test_period(date(2023, 1, 1))
