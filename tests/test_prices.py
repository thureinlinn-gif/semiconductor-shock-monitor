import pandas as pd
import pytest

from semiconductor_shock_monitor.prices import TICKERS, check_prices


def invented_table(dates):
    return pd.DataFrame(100.0, index=pd.to_datetime(dates), columns=TICKERS)


def test_complete_tuning_table_passes():
    check_prices(invented_table(["2022-12-29", "2022-12-30"]))


def test_test_period_date_is_rejected():
    with pytest.raises(ValueError, match="locked test period"):
        check_prices(invented_table(["2022-12-30", "2023-01-03"]))


def test_missing_price_is_rejected():
    prices = invented_table(["2022-12-29", "2022-12-30"])
    prices.iloc[0, 0] = None
    with pytest.raises(ValueError, match="missing"):
        check_prices(prices)


def test_missing_ticker_is_rejected():
    with pytest.raises(ValueError, match="tickers"):
        check_prices(invented_table(["2022-12-30"]).drop(columns="TSM"))
