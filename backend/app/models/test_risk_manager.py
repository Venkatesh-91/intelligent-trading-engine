
from backend.app.models.risk_manager import RiskManager


def test_risk_manager():

    risk = RiskManager(
        initial_capital=10000,
        risk_per_trade=0.01,
        max_position_size=0.20,
        stop_loss_pct=0.02,
        take_profit_pct=0.04
    )

    entry_price = 50000

    quantity = risk.calculate_position_size(
        entry_price
    )

    stop_loss = risk.calculate_stop_loss(
        entry_price,
        side="BUY"
    )

    take_profit = risk.calculate_take_profit(
        entry_price,
        side="BUY"
    )

    max_exposure = risk.calculate_max_exposure()

    print("\nRisk Management Results")
    print("-----------------------")

    print(f"Initial Capital: {risk.initial_capital}")
    print(f"Entry Price: {entry_price}")
    print(f"Position Quantity: {quantity:.6f}")
    print(f"Position Value: {quantity * entry_price:.2f}")
    print(f"Stop Loss: {stop_loss:.2f}")
    print(f"Take Profit: {take_profit:.2f}")
    print(f"Maximum Exposure: {max_exposure:.2f}")

    assert quantity > 0
    assert quantity * entry_price <= max_exposure
    assert stop_loss < entry_price
    assert take_profit > entry_price

    print("\nRisk management test passed!")


if __name__ == "__main__":

    test_risk_manager()
