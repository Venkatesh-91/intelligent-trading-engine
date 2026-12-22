

import unittest

from backend.app.models.execution_engine import (
    SimulatedExecutionEngine
)


class TestExecutionEngine(unittest.TestCase):

    def test_successful_buy_and_sell(self):

        engine = SimulatedExecutionEngine(10000)

        buy = engine.execute_buy("BTC-USD", 50000, 0.04)
        sell = engine.execute_sell("BTC-USD", 52000, 0.04)

        summary = engine.get_account_summary(
            market_prices={"BTC-USD": 52000}
        )

        self.assertEqual(buy["status"], "FILLED")
        self.assertEqual(sell["status"], "FILLED")
        self.assertEqual(summary["cash_balance"], 10080)
        self.assertEqual(summary["total_equity"], 10080)
        self.assertEqual(summary["total_orders"], 2)

    def test_insufficient_cash(self):

        engine = SimulatedExecutionEngine(1000)

        with self.assertRaisesRegex(ValueError, "Insufficient cash"):
            engine.execute_buy("BTC-USD", 50000, 1)

        self.assertEqual(engine.cash_balance, 1000)
        self.assertEqual(engine.positions, {})
        self.assertEqual(len(engine.order_history), 0)

    def test_overselling(self):

        engine = SimulatedExecutionEngine(10000)

        engine.execute_buy("BTC-USD", 50000, 0.02)

        with self.assertRaisesRegex(ValueError, "Insufficient asset"):
            engine.execute_sell("BTC-USD", 50000, 0.03)

        self.assertEqual(engine.positions["BTC-USD"], 0.02)
        self.assertEqual(len(engine.order_history), 1)


if __name__ == "__main__":

    unittest.main(verbosity=2)


