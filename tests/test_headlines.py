import re
from datetime import date

import pytest

from semiconductor_shock_monitor.headlines import (
    DOWNLOAD_PATTERN,
    YEARS,
    count_query,
    date_range,
    headline_query,
)


def test_years_join_up_and_stop_before_2023():
    ranges = [date_range(year) for year in YEARS]
    assert ranges[0][0] == date(2019, 9, 23)
    assert ranges[-1][1] == date(2023, 1, 1)
    for (_, end), (next_start, _) in zip(ranges, ranges[1:]):
        assert end == next_start


@pytest.mark.parametrize("build_query", [headline_query, count_query])
def test_every_search_has_date_limits_and_2023_is_refused(build_query):
    query = build_query(2022)
    assert "_PARTITIONTIME < TIMESTAMP('2023-01-01')" in query
    assert "DATE < 20230101000000" in query
    with pytest.raises(ValueError, match="before the lock"):
        build_query(2023)


def test_download_words_catch_chips_and_taiwan_only():
    assert re.search(DOWNLOAD_PATTERN, "INVENTED: Chipmakers fall")
    assert re.search(DOWNLOAD_PATTERN, "INVENTED: Taipei holds talks")
    assert not re.search(DOWNLOAD_PATTERN, "INVENTED: Wheat harvest grows")
