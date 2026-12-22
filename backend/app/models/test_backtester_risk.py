
import unittest
import pandas as pd

from backend.app.models.backtester import TradingBacktester


class TestBacktesterRisk(unittest.TestCase):

    def create_data(self, high, low, close):

        return pd.DataFrame({
            "Datetime": pd.date_range(
                "2026-01-01",
                periods=2,
                freq="h"
            ),
            "Open": [100, 100],
            "High": [101, high],
            "Low": [99, low],
            "Close": [100, close],
            "Trading_Signal": ["BUY", "HOLD"]
        })

    def test_stop_loss(self):

        data = self.create_data(
            high=101,
            low=97,
            close=99
        )

        engine = TradingBacktester(initial_capital=10000)
        results = engine.run_backtest(data)

        trades = results["trades"]

        self.assertEqual(trades.iloc[0]["Action"], "BUY")
        self.assertEqual(trades.iloc[1]["Action"], "SELL")
        self.assertEqual(trades.iloc[1]["Reason"], "Stop Loss")
        self.assertAlmostEqual(trades.iloc[1]["Price"], 98)

        print("Stop-loss test passed!")

    def test_take_profit(self):

        data = self.create_data(
            high=105,
            low=99,
            close=103
        )

        engine = TradingBacktester(initial_capital=10000)
        results = engine.run_backtest(data)

        trades = results["trades"]

        self.assertEqual(trades.iloc[0]["Action"], "BUY")
        self.assertEqual(trades.iloc[1]["Action"], "SELL")
        self.assertEqual(trades.iloc[1]["Reason"], "Take Profit")
        self.assertAlmostEqual(trades.iloc[1]["Price"], 104)

        print("Take-profit test passed!")


if __name__ == "__main__":
    unittest.main(verbosity=2)
