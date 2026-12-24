
import math
import pandas as pd


class PerformanceAnalyzer:

    def __init__(self, periods_per_year=8760):

        if periods_per_year <= 0:
            raise ValueError("Periods per year must be positive.")

        self.periods_per_year = periods_per_year

    @staticmethod
    def _validate_number(value, field_name, allow_zero=True):

        try:
            number = float(value)
        except (TypeError, ValueError):
            raise ValueError(f"Invalid numeric value for {field_name}.")

        if not math.isfinite(number):
            raise ValueError(f"{field_name} must be finite.")

        if allow_zero and number < 0:
            raise ValueError(f"{field_name} cannot be negative.")

        if not allow_zero and number <= 0:
            raise ValueError(f"{field_name} must be positive.")

        return number

    @staticmethod
    def _calculate_profit_factor(winning_pnl, losing_pnl):

        total_profit = sum(winning_pnl)
        total_loss = abs(sum(losing_pnl))

        if total_loss == 0:
            return None

        return float(total_profit / total_loss)

    def analyze(self, backtest_results):

        if not isinstance(backtest_results, dict):
            raise ValueError("Invalid backtest results.")

        required_result_keys = [
            "trades",
            "equity_curve",
            "total_return_pct",
            "max_drawdown_pct"
        ]

        if not all(key in backtest_results for key in required_result_keys):
            raise ValueError("Missing required backtest results.")

        trades = backtest_results["trades"]
        equity = backtest_results["equity_curve"]

        if not isinstance(trades, pd.DataFrame):
            raise ValueError("Trade history must be a DataFrame.")

        if not isinstance(equity, pd.DataFrame):
            raise ValueError("Equity curve must be a DataFrame.")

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

            action = str(trade["Action"]).upper()

            price = self._validate_number(
                trade["Price"], "Trade price", allow_zero=False
            )

            quantity = self._validate_number(
                trade["Quantity"], "Trade quantity", allow_zero=False
            )

            fee = self._validate_number(
                trade["Fee"], "Trade fee"
            )

            total_fees += fee

            if action == "BUY":

                if open_buy is not None:
                    raise ValueError("Overlapping BUY positions detected.")

                open_buy = {
                    "price": price,
                    "quantity": quantity,
                    "fee": fee
                }

            elif action == "SELL":

                if open_buy is None:
                    raise ValueError("SELL without a matching BUY.")

                if not math.isclose(
                    open_buy["quantity"],
                    quantity,
                    rel_tol=1e-9,
                    abs_tol=1e-12
                ):
                    raise ValueError(
                        "BUY and SELL quantities do not match."
                    )

                gross_pnl = (
                    (price - open_buy["price"]) * quantity
                )

                trade_fees = open_buy["fee"] + fee

                net_pnl = gross_pnl - trade_fees

                completed_trades.append({
                    "gross_pnl": gross_pnl,
                    "net_pnl": net_pnl
                })

                open_buy = None

            else:
                raise ValueError(f"Unsupported trade action: {action}")

        if open_buy is not None:
            raise ValueError("Unclosed BUY position detected.")

        gross_pnl_values = [
            trade["gross_pnl"] for trade in completed_trades
        ]

        net_pnl_values = [
            trade["net_pnl"] for trade in completed_trades
        ]

        gross_winning_trades = [
            pnl for pnl in gross_pnl_values if pnl > 0
        ]

        gross_losing_trades = [
            pnl for pnl in gross_pnl_values if pnl < 0
        ]

        winning_trades = [
            pnl for pnl in net_pnl_values if pnl > 0
        ]

        losing_trades = [
            pnl for pnl in net_pnl_values if pnl < 0
        ]

        total_round_trips = len(completed_trades)

        win_rate = (
            len(winning_trades) / total_round_trips * 100
            if total_round_trips else 0.0
        )

        gross_profit = sum(gross_winning_trades)

        gross_loss = abs(sum(gross_losing_trades))

        net_profit = sum(net_pnl_values)

        gross_profit_factor = self._calculate_profit_factor(
            gross_winning_trades,
            gross_losing_trades
        )

        net_profit_factor = self._calculate_profit_factor(
            winning_trades,
            losing_trades
        )

        average_win = (
            sum(winning_trades) / len(winning_trades)
            if winning_trades else 0.0
        )

        average_loss = (
            sum(losing_trades) / len(losing_trades)
            if losing_trades else 0.0
        )

        equity_values = equity["Portfolio_Value"].astype(float)

        if not all(math.isfinite(value) and value > 0 for value in equity_values):
            raise ValueError("Equity values must be finite and positive.")

        returns = equity_values.pct_change().dropna()

        if len(returns) > 1 and returns.std(ddof=1) > 0:

            sharpe_ratio = (
                returns.mean()
                / returns.std(ddof=1)
                * math.sqrt(self.periods_per_year)
            )

        else:
            sharpe_ratio = 0.0

        return {
            "total_round_trips": total_round_trips,
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "win_rate_pct": float(win_rate),

            "gross_profit": float(gross_profit),
            "gross_loss": float(gross_loss),
            "gross_profit_factor": gross_profit_factor,

            "net_profit": float(net_profit),
            "profit_factor": net_profit_factor,

            "average_win": float(average_win),
            "average_loss": float(average_loss),

            "total_fees": float(total_fees),
            "sharpe_ratio": float(sharpe_ratio),

            "total_return_pct": float(
                backtest_results["total_return_pct"]
            ),

            "max_drawdown_pct": float(
                backtest_results["max_drawdown_pct"]
            )
        }
