

import pandas as pd

from backend.app.models.backtester import TradingBacktester


def test_backtester():

    test_data = pd.DataFrame({

        "Datetime": pd.date_range(
            start="2026-01-01",
            periods=10,
            freq="h"
        ),

        "Open": [
            50000, 50200, 50800, 51300, 51800,
            51200, 50600, 50100, 50900, 51700
        ],

        "Close": [
            50100, 50500, 51000, 51500, 52000,
            51000, 50500, 50000, 51000, 52000
        ],
        "High": [
    50300, 50600, 51100, 51600, 52100,
    51300, 50700, 50200, 51100, 52100
],

"Low": [
    49900, 50100, 50700, 51200, 51700,
    50900, 50400, 49900, 50800, 51600
],
        "Trading_Signal": [
            "BUY",
            "HOLD",
            "HOLD",
            "SELL",
            "BUY",
            "HOLD",
            "SELL",
            "BUY",
            "HOLD",
            "SELL"
        ]
    })

    backtester = TradingBacktester(
        initial_capital=10000,
        trading_fee=0.001
    )

    results = backtester.run_backtest(test_data)

    print("\nBacktesting Results")
    print("-------------------")

    print(f"Initial Capital: ${results['initial_capital']:.2f}")
    print(f"Final Equity: ${results['final_equity']:.2f}")
    print(f"Total Return: {results['total_return_pct']:.2f}%")
    print(f"Maximum Drawdown: {results['max_drawdown_pct']:.2f}%")
    print(f"Total Order Executions: {results['total_trades']}")

    print("\nTrade History")
    print(results["trades"].to_string(index=False))

    # Verify next-candle execution.
    first_trade = results["trades"].iloc[0]

    assert first_trade["Action"] == "BUY"
    assert first_trade["Price"] == 50200

    # Verify final liquidation.
    assert results["trades"].iloc[-1]["Action"] == "SELL"

    # Verify account and equity results.
    assert results["final_equity"] > 0
    assert not results["equity_curve"].empty

    assert abs(
        results["equity_curve"].iloc[-1]["Portfolio_Value"]
        - results["final_equity"]
    ) < 0.01

    print("\nBacktesting test passed!")


if __name__ == "__main__":
    test_backtester()

