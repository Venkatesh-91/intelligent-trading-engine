
import unittest
import pandas as pd

from backend.app.analytics.performance_analyzer import PerformanceAnalyzer
from backend.app.models.backtester import TradingBacktester


class TestPerformanceAnalyzer(unittest.TestCase):

    def test_performance_analysis(self):

        data = pd.DataFrame({

            "Datetime": pd.date_range(
                "2026-01-01",
                periods=6,
                freq="h"
            ),

            "Open": [100, 100, 103, 105, 108, 110],
            "High": [101, 104, 106, 109, 111, 112],
            "Low": [99, 99, 102, 104, 107, 109],
            "Close": [100, 103, 105, 108, 110, 111],

            "Trading_Signal": [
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

        results = backtester.run_backtest(data)

        analyzer = PerformanceAnalyzer()

        metrics = analyzer.analyze(results)

        print("\nPerformance Analytics")
        print("---------------------")

        for key, value in metrics.items():
            print(f"{key}: {value}")

        self.assertEqual(metrics["total_round_trips"], 2)

        self.assertGreaterEqual(metrics["win_rate_pct"], 0)

        self.assertGreaterEqual(metrics["total_fees"], 0)

        self.assertGreaterEqual(metrics["gross_profit"], 0)

        self.assertGreaterEqual(metrics["gross_loss"], 0)

        self.assertTrue(
            isinstance(metrics["sharpe_ratio"], float)
        )

        print("\nPerformance analytics test passed!")


if __name__ == "__main__":
    unittest.main(verbosity=2)
