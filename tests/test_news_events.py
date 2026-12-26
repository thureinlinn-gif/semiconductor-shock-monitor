"""Every number and headline here is INVENTED."""

import pandas as pd
import pytest

from semiconductor_shock_monitor.news_events import (
    add_spikes, daily_news, find_events, news_day, usable_days, usual_share,
)

DAYS = pd.bdate_range("2021-01-04", periods=80)


def level_news(event_type="military tension", changes=None, sites=20):
    share = pd.Series(1.0, index=range(80))
    for i, value in (changes or {}).items():
        share[i] = value
    return pd.DataFrame({
        "event_type": event_type, "day": DAYS, "headlines": 5, "sites": sites, "easing_share": 0.0,
        "top_headline": "x", "usable": True, "share": share,
    })


def events(*tables):
    joined = pd.concat(tables, ignore_index=True)
    return find_events(add_spikes(joined), DAYS, DAYS[0], DAYS[-1])


def test_news_after_the_close_or_on_a_weekend_moves_to_the_next_trading_day():
    seen = pd.Series([20210104210000, 20210104211500, 20210109120000])  # 4 pm is 21:00 UTC
    assert news_day(seen, pd.bdate_range("2020-12-31", periods=10)).tolist() == [
        pd.Timestamp("2021-01-04"), pd.Timestamp("2021-01-05"), pd.Timestamp("2021-01-11"),
    ]


def test_a_gap_removes_that_day_and_the_next_five():
    times = pd.date_range("2021-01-04 21:15", "2021-01-29 21:00", freq="15min")
    times = times[~((times > "2021-01-11 21:00") & (times <= "2021-01-12 10:00"))]  # over half a day
    counts = pd.DataFrame({"seen_at_utc": times.strftime("%Y%m%d%H%M%S").astype(int), "english_articles": 1})
    days = usable_days(counts, DAYS[:20])
    assert days.index[~days["usable"]].tolist() == list(pd.bdate_range("2021-01-12", periods=6))


def test_copies_count_once_but_every_site_counts():
    headlines = pd.DataFrame({
        "seen_at_utc": [20210105150000] * 3, "site": ["a", "b", "c"],
        "headline": ["Warships near Taiwan", "WARSHIPS near Taiwan", "Taiwan military drill"],
    })
    days = pd.DataFrame({"articles": 100, "usable": True}, index=DAYS[1:3])
    row = daily_news(headlines, days, DAYS[:3]).query("event_type == 'military tension'").iloc[0]
    assert (row["headlines"], row["sites"], row["share"]) == (2, 3, pytest.approx(0.02))


def test_three_times_usual_is_an_event_and_less_is_not():
    assert events(level_news(changes={65: 3.0, 75: 2.9}))["day"].tolist() == [DAYS[65]]


def test_too_few_sites_is_not_an_event():
    assert events(level_news(changes={65: 9.0}, sites=9)).empty


def test_same_type_stays_quiet_for_five_days():
    found = events(level_news(changes={62: 5.0, 67: 5.0, 68: 5.0}))
    assert found["day"].tolist() == [DAYS[62], DAYS[68]]


def test_the_larger_spike_wins_the_day():
    found = events(level_news(changes={65: 4.0}), level_news("demand news", {65: 6.0}))
    assert found["event_type"].tolist() == ["demand news"]


def test_later_news_cannot_change_an_earlier_event():
    early = add_spikes(level_news(changes={65: 4.0}))
    late = add_spikes(level_news(changes={65: 4.0, 70: 99.0}))
    assert early["times_usual"].iloc[60:70].tolist() == late["times_usual"].iloc[60:70].tolist()


def test_usual_share_when_the_median_is_zero():
    assert usual_share(pd.Series([0, 0, 0, 0.2, 0.1])) == 0.1
    assert usual_share(pd.Series([0.0, 0.0])) is None
