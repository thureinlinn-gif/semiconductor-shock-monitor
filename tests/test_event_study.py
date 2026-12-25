import numpy as np
import pandas as pd
import pytest

from semiconductor_shock_monitor.event_study import (
    abnormal_returns,
    average_car,
    daily_returns,
    estimation_rows,
    fit_market_model,
)
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices

EVENT = 200


def measured_car(shock, window=(-1, 1), **options):
    returns = daily_returns(make_invented_prices(shock, EVENT, **options))
    return average_car(abnormal_returns(returns, MARKET, EVENT, window))


def test_daily_return_matches_hand_calculation():
    prices = pd.DataFrame({"stock": [100.0, 95.0]})
    assert daily_returns(prices)["stock"].iloc[1] == pytest.approx(-0.05)


def test_market_model_recovers_known_alpha_and_beta():
    market = pd.Series(np.linspace(-0.02, 0.02, 120))
    alpha, beta = fit_market_model(0.001 + 1.5 * market, market)
    assert alpha == pytest.approx(0.001)
    assert beta == pytest.approx(1.5)


@pytest.mark.parametrize("window", [(-1, 1), (0, 5)])
def test_planted_shock_is_exact_without_noise(window):
    assert measured_car(-0.05, window, noise=0) == pytest.approx(-0.05)


def test_planted_shock_is_recovered_on_average_with_noise():
    results = [measured_car(-0.05, seed=seed) for seed in range(100)]
    assert np.mean(results) == pytest.approx(-0.05, abs=0.003)


def test_no_shock_gives_about_zero_on_average():
    results = [measured_car(0, seed=seed) for seed in range(100)]
    assert np.mean(results) == pytest.approx(0, abs=0.003)


def test_estimation_window_stops_before_the_event_and_skips_earlier_events():
    rows = estimation_rows(EVENT)
    assert (rows[0], rows[-1], len(rows)) == (70, 189, 120)
    assert set(rows) - set(estimation_rows(EVENT, (150,))) == {149, 150, 151}


def test_too_little_history_is_rejected():
    with pytest.raises(ValueError, match="history"):
        estimation_rows(100)
    with pytest.raises(ValueError, match="usable days"):
        fit_market_model(pd.Series([0.01] * 79), pd.Series([0.01] * 79))


def test_missing_event_return_is_rejected():
    returns = daily_returns(make_invented_prices(-0.05, EVENT))
    returns.iloc[EVENT, 3] = np.nan
    with pytest.raises(ValueError, match="missing"):
        abnormal_returns(returns, MARKET, EVENT, (-1, 1))
