"""Plant a -5% shock in INVENTED prices and check that the maths finds it."""

from semiconductor_shock_monitor.event_study import abnormal_returns, average_car, daily_returns
from semiconductor_shock_monitor.invented_prices import MARKET, make_invented_prices

EVENT_ROW = 200


def main() -> None:
    """Print the planted and measured shock for both study windows."""
    print("INVENTED PRICES - not real market results")
    for shock in (-0.05, 0.0):
        returns = daily_returns(make_invented_prices(shock, EVENT_ROW))
        for window in ((-1, 1), (0, 5)):
            car = average_car(abnormal_returns(returns, MARKET, EVENT_ROW, window))
            print(f"planted {shock:+.1%} | window {window} | measured {car:+.2%}")


if __name__ == "__main__":
    main()
