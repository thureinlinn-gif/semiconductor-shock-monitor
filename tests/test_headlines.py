import re
from datetime import date

import pytest

from semiconductor_shock_monitor import headlines
from semiconductor_shock_monitor.headlines import (
    DOWNLOAD_PATTERN,
    TEST_YEARS,
    YEARS,
    count_query,
    date_range,
    headline_query,
)


def test_years_join_up_and_stop_at_the_end_of_november_2026():
    ranges = [date_range(year) for year in YEARS + TEST_YEARS]
    assert ranges[0][0] == date(2019, 9, 23)
    assert ranges[-1][1] == date(2026, 12, 1)
    for (_, end), (next_start, _) in zip(ranges, ranges[1:]):
        assert end == next_start


@pytest.mark.parametrize("build_query", [headline_query, count_query])
def test_every_search_has_date_limits_and_2023_needs_the_lock(build_query, monkeypatch):
    query = build_query(2022)
    assert "_PARTITIONTIME < TIMESTAMP('2023-01-01')" in query
    assert "DATE < 20230101000000" in query
    with pytest.raises(ValueError, match="part of the study"):
        build_query(2027)

    def no_lock():
        raise PermissionError("not locked")

    monkeypatch.setattr(headlines, "changed_since_lock", no_lock)
    build_query(2022)
    with pytest.raises(PermissionError):
        build_query(2023)


def test_download_words_catch_chips_and_taiwan_only():
    assert re.search(DOWNLOAD_PATTERN, "INVENTED: Chipmakers fall")
    assert re.search(DOWNLOAD_PATTERN, "INVENTED: Taipei holds talks")
    assert not re.search(DOWNLOAD_PATTERN, "INVENTED: Wheat harvest grows")
