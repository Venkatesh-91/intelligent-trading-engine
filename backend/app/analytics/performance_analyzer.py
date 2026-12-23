
import math
import pandas as pd


class PerformanceAnalyzer:

    def __init__(self, periods_per_year=8760):

        if periods_per_year <= 0:
            raise ValueError("Periods per year must be positive.")

        self.periods_per_year = periods_per_year

    def analyze(self, backtest_results):

        trades = backtest_results["trades"]
        equity = backtest_results["equity_curve"]

        required_trade_columns = [
            "Action", "Price", "Quantity", "Fee"
        ]

        required_equity_columns = [
            "Datetime", "Portfolio_Value"
        ]

        if not all(c in trades.columns for c in required_trade_columns):
            raise ValueError("Invalid trade history.")

        if not all(c in equity.columns for c in required_equity_columns):
            raise ValueError("Invalid equity curve.")

        completed_trades = []
        open_buy = None

        total_fees = 0.0

        for _, trade in trades.iterrows():

            total_fees += float(trade["Fee"])

            if trade["Action"] == "BUY":
                if open_buy is not None:
                    raise ValueError("Overlapping BUY positions detected.")

                open_buy = trade

            elif trade["Action"] == "SELL":

                if open_buy is None:
                    raise ValueError("SELL without a matching BUY.")

                quantity = min(
                    float(open_buy["Quantity"]),
                    float(trade["Quantity"])
                )

                pnl = (
                    (float(trade["Price"]) - float(open_buy["Price"]))
                    * quantity
                    - float(open_buy["Fee"])
                    - float(trade["Fee"])
                )

                completed_trades.append(pnl)
                open_buy = None

        pnl_series = pd.Series(completed_trades, dtype=float)

        winning_trades = pnl_series[pnl_series > 0]
        losing_trades = pnl_series[pnl_series < 0]

        total_round_trips = len(pnl_series)

        win_rate = (
            len(winning_trades) / total_round_trips * 100
            if total_round_trips else 0.0
        )

        gross_profit = winning_trades.sum()
        gross_loss = abs(losing_trades.sum())

        profit_factor = (
            gross_profit / gross_loss
            if gross_loss > 0
            else None
        )

        average_win = (
            winning_trades.mean()
            if not winning_trades.empty else 0.0
        )

        average_loss = (
            losing_trades.mean()
            if not losing_trades.empty else 0.0
        )

        returns = (
            equity["Portfolio_Value"]
            .astype(float)
            .pct_change()
            .dropna()
        )

        if len(returns) > 1 and returns.std(ddof=1) > 0:

            sharpe_ratio = (
                returns.mean() / returns.std(ddof=1)
                * math.sqrt(self.periods_per_year)
            )

        else:
            sharpe_ratio = 0.0

        return {
            "total_round_trips": total_round_trips,
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "win_rate_pct": win_rate,
            "gross_profit": float(gross_profit),
            "gross_loss": float(gross_loss),
            "profit_factor": profit_factor,
            "average_win": float(average_win),
            "average_loss": float(average_loss),
            "total_fees": total_fees,
            "sharpe_ratio": float(sharpe_ratio),
            "total_return_pct": float(
                backtest_results["total_return_pct"]
            ),
            "max_drawdown_pct": float(
                backtest_results["max_drawdown_pct"]
            )
        }
