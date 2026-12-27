"""All prices, events and results here are INVENTED."""

import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts"))
from rehearse_on_invented_prices import PLANTED, invented_study  # noqa: E402

from semiconductor_shock_monitor.event_study import abnormal_returns, average_car, daily_returns
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices
from semiconductor_shock_monitor.study import (
    MAIN_WINDOW, SECOND_WINDOW, car_by_day, clean_events, holm, placebo_draws, placebo_p_value,
    t_test_p_value, types_differ_p_value,
)


def test_overlap_rules_for_both_windows():
    events = pd.DataFrame({"row": [10, 12, 13, 30, 36], "event_type": ["a", "b", "b", "a", "b"]})
    assert clean_events(events, MAIN_WINDOW)["row"].tolist() == [10, 13, 30, 36]
    assert clean_events(events, SECOND_WINDOW)["row"].tolist() == [30, 36]


@pytest.mark.parametrize("window", [MAIN_WINDOW, SECOND_WINDOW])
def test_fast_version_matches_the_simple_maths(window):
    returns = daily_returns(make_invented_prices(-0.05))
    simple = average_car(abnormal_returns(returns, MARKET, 200, window, (150,)))
    assert car_by_day(returns, MARKET, [200], window, (150, 200, 210))[200] == pytest.approx(simple)


def test_random_days_match_the_quarters_and_keep_their_distance():
    quarters = pd.Series(["q1"] * 60 + ["q2"] * 60, index=range(100, 220))
    draws = placebo_draws(quarters.loc[[105, 120, 190]], quarters, draws=200)
    assert ((draws < 160).sum(axis=1) == 2).all()
    assert (np.diff(np.sort(draws, axis=1), axis=1) >= 6).all()
    assert (draws == placebo_draws(quarters.loc[[105, 120, 190]], quarters, draws=200)).all()


def test_p_value_counts_the_real_result_as_one_draw():
    assert placebo_p_value(10, np.array([-1.0, 1.0, 0.0])) == pytest.approx(1 / 4)


def test_holm_matches_a_hand_calculation():
    result = holm(pd.Series({"a": 0.01, "b": 0.04, "c": 0.03}))
    assert result.to_dict() == pytest.approx({"a": 0.03, "b": 0.06, "c": 0.06})


def test_t_test_matches_the_printed_table():
    values = np.array([-1.0, 1.0] * 5)
    wanted = 2.262  # the 5% point for 10 values
    values = values + wanted * values.std(ddof=1) / np.sqrt(10)
    assert t_test_p_value(values) == pytest.approx(0.05, abs=0.0005)


def test_shuffling_labels_finds_a_clear_difference_only():
    types = np.array(["a"] * 10 + ["b"] * 10)
    noise = np.random.default_rng(1).normal(0, 1, 20)
    assert types_differ_p_value(noise + np.where(types == "a", 5, 0), types, 500) < 0.01
    assert types_differ_p_value(np.ones(20), types, 100) == 1


def test_study_finds_the_planted_effect():
    table, differ = invented_study(seed=1, draws=500)
    assert table.loc["export restriction", "average_car"] == pytest.approx(-0.03, abs=0.01)
    assert table.loc["export restriction", "holm_p"] < 0.05
    assert table.loc["military tension", "holm_p"] > 0.05
    assert np.isnan(table.loc["demand news", "placebo_p"])  # comparison only
    assert differ < 0.05
    assert PLANTED["export restriction"] == -0.03
