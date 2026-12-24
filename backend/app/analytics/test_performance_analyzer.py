
import unittest
import pandas as pd

from backend.app.analytics.performance_analyzer import PerformanceAnalyzer
from backend.app.models.backtester import TradingBacktester


class TestPerformanceAnalyzer(unittest.TestCase):

    def setUp(self):
        self.analyzer = PerformanceAnalyzer()

    def make_results(self, trades):

        return {
            "trades": pd.DataFrame(
                trades,
                columns=["Action", "Price", "Quantity", "Fee"]
            ),

            "equity_curve": pd.DataFrame({
                "Datetime": pd.date_range(
                    "2026-01-01",
                    periods=2,
                    freq="h"
                ),
                "Portfolio_Value": [10000, 10100]
            }),

            "total_return_pct": 1.0,
            "max_drawdown_pct": 0.0
        }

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

        metrics = self.analyzer.analyze(results)

        print("\nPerformance Analytics")
        print("---------------------")

        for key, value in metrics.items():
            print(f"{key}: {value}")

        self.assertEqual(metrics["total_round_trips"], 2)
        self.assertEqual(metrics["win_rate_pct"], 100.0)
        self.assertGreaterEqual(metrics["total_fees"], 0)
        self.assertGreaterEqual(metrics["gross_profit"], 0)
        self.assertGreaterEqual(metrics["gross_loss"], 0)

        self.assertIsInstance(metrics["net_profit"], float)

        self.assertIsInstance(
            metrics["gross_profit_factor"],
            (float, type(None))
        )

        self.assertIsInstance(
            metrics["profit_factor"],
            (float, type(None))
        )

        self.assertAlmostEqual(
            metrics["net_profit"],
            metrics["gross_profit"]
            - metrics["gross_loss"]
            - metrics["total_fees"],
            places=6
        )

        self.assertIsInstance(metrics["sharpe_ratio"], float)


    def test_mixed_winning_and_losing_trades(self):

        results = self.make_results([
            ("BUY", 100, 1.0, 1.0),
            ("SELL", 120, 1.0, 1.0),

            ("BUY", 100, 1.0, 1.0),
            ("SELL", 80, 1.0, 1.0)
        ])

        metrics = self.analyzer.analyze(results)

        self.assertEqual(metrics["total_round_trips"], 2)
        self.assertEqual(metrics["winning_trades"], 1)
        self.assertEqual(metrics["losing_trades"], 1)

        self.assertAlmostEqual(metrics["win_rate_pct"], 50.0)

        self.assertAlmostEqual(metrics["gross_profit"], 20.0)
        self.assertAlmostEqual(metrics["gross_loss"], 20.0)

        self.assertAlmostEqual(metrics["total_fees"], 4.0)
        self.assertAlmostEqual(metrics["net_profit"], -4.0)

        self.assertAlmostEqual(metrics["profit_factor"], 18.0 / 22.0)
        self.assertAlmostEqual(metrics["gross_profit_factor"], 1.0)


    def test_sell_without_buy(self):

        results = self.make_results([
            ("SELL", 105, 1.0, 0.10)
        ])

        with self.assertRaises(ValueError):
            self.analyzer.analyze(results)

    def test_overlapping_buy_positions(self):

        results = self.make_results([
            ("BUY", 100, 1.0, 0.10),
            ("BUY", 105, 1.0, 0.10)
        ])

        with self.assertRaises(ValueError):
            self.analyzer.analyze(results)

    def test_mismatched_buy_sell_quantity(self):

        results = self.make_results([
            ("BUY", 100, 1.0, 0.10),
            ("SELL", 110, 0.5, 0.10)
        ])

        with self.assertRaises(ValueError):
            self.analyzer.analyze(results)

    def test_unclosed_buy_position(self):

        results = self.make_results([
            ("BUY", 100, 1.0, 0.10)
        ])

        with self.assertRaises(ValueError):
            self.analyzer.analyze(results)


if __name__ == "__main__":
    unittest.main(verbosity=2)
