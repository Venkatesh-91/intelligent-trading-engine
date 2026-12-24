
import math
import pandas as pd

from backend.app.models.risk_manager import RiskManager


class TradingBacktester:

    def __init__(
        self,
        initial_capital=10000,
        trading_fee=0.001
    ):

        if not math.isfinite(initial_capital) or initial_capital <= 0:
            raise ValueError("Initial capital must be positive.")

        if not math.isfinite(trading_fee) or not 0 <= trading_fee < 1:
            raise ValueError("Invalid trading fee.")

        self.initial_capital = initial_capital
        self.trading_fee = trading_fee

        self.risk_manager = RiskManager(
            initial_capital=initial_capital
        )

        self.capital = initial_capital
        self.position = 0.0

        self.stop_loss = None
        self.take_profit = None

        self.trades = []
        self.equity_curve = []

    # 1. Execute BUY using risk-based position sizing
    def buy(self, price, timestamp):

        if not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid BUY price.")

        if self.position > 0:
            return

        self.risk_manager.current_capital = self.capital

        quantity = self.risk_manager.calculate_position_size(price)

        investment = quantity * price
        fee = investment * self.trading_fee

        if investment + fee > self.capital:
            raise ValueError("Insufficient capital.")

        self.capital -= investment + fee
        self.position = quantity

        self.stop_loss = self.risk_manager.calculate_stop_loss(
            price, side="BUY"
        )

        self.take_profit = self.risk_manager.calculate_take_profit(
            price, side="BUY"
        )

        self.trades.append({
            "Datetime": timestamp,
            "Action": "BUY",
            "Price": price,
            "Quantity": quantity,
            "Fee": fee,
            "Reason": "Trading Signal"
        })

    # 2. Execute SELL and close the position
    def sell(self, price, timestamp, reason="Trading Signal"):

        if not math.isfinite(price) or price <= 0:
            raise ValueError("Invalid SELL price.")

        if self.position <= 0:
            return

        quantity = self.position

        gross_value = quantity * price
        fee = gross_value * self.trading_fee

        self.capital += gross_value - fee

        self.trades.append({
            "Datetime": timestamp,
            "Action": "SELL",
            "Price": price,
            "Quantity": quantity,
            "Fee": fee,
            "Reason": reason
        })

        self.position = 0.0
        self.stop_loss = None
        self.take_profit = None

    # 3. Check stop-loss and take-profit levels
    def check_exit_conditions(self, row):

        if self.position <= 0:
            return

        open_price = float(row["Open"])
        high_price = float(row["High"])
        low_price = float(row["Low"])
        timestamp = row["Datetime"]

        # Handle price gaps at candle open.
        if open_price <= self.stop_loss:
            self.sell(open_price, timestamp, "Stop Loss")
            return

        if open_price >= self.take_profit:
            self.sell(open_price, timestamp, "Take Profit")
            return

        # If both levels are touched, assume stop-loss first.
        if low_price <= self.stop_loss:
            self.sell(self.stop_loss, timestamp, "Stop Loss")
            return

        if high_price >= self.take_profit:
            self.sell(self.take_profit, timestamp, "Take Profit")

    # 4. Run historical simulation
    def run_backtest(self, data):

        required_columns = [
            "Datetime",
            "Open",
            "High",
            "Low",
            "Close",
            "Trading_Signal"
        ]

        missing = [
            column for column in required_columns
            if column not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        if data.empty:
            raise ValueError("Backtest data is empty.")

        self.capital = self.initial_capital
        self.position = 0.0
        self.stop_loss = None
        self.take_profit = None

        self.risk_manager.current_capital = self.initial_capital

        self.trades = []
        self.equity_curve = []

        data = data.sort_values(
            "Datetime"
        ).reset_index(drop=True)

        # Record initial portfolio value before any trades.
        first_timestamp = data.iloc[0]["Datetime"]

        self.equity_curve.append({
            "Datetime": first_timestamp,
            "Portfolio_Value": self.initial_capital
        })

        for i in range(1, len(data)):

            previous_row = data.iloc[i - 1]
            current_row = data.iloc[i]

            signal = previous_row["Trading_Signal"]
            execution_price = float(current_row["Open"])
            timestamp = current_row["Datetime"]

            if not math.isfinite(execution_price) or execution_price <= 0:
                raise ValueError("Invalid opening price.")

            # Execute previous candle's signal at current open.
            if signal == "BUY":
                self.buy(execution_price, timestamp)

            elif signal == "SELL":
                self.sell(execution_price, timestamp)

            # Check protective exits using current candle data.
            self.check_exit_conditions(current_row)

            close_price = float(current_row["Close"])

            if not math.isfinite(close_price) or close_price <= 0:
                raise ValueError("Invalid closing price.")

            portfolio_value = (
                self.capital + self.position * close_price
            )

            self.equity_curve.append({
                "Datetime": timestamp,
                "Portfolio_Value": portfolio_value
            })

        # Liquidate any remaining position.
        if self.position > 0:

            final_row = data.iloc[-1]

            self.sell(
                float(final_row["Close"]),
                final_row["Datetime"],
                "End of Backtest"
            )

            # Reflect final liquidation fees in equity.
            self.equity_curve[-1]["Portfolio_Value"] = self.capital

        return self.get_results()

    # 5. Calculate performance metrics
    def get_results(self):

        equity = pd.DataFrame(self.equity_curve)
        trades = pd.DataFrame(self.trades)

        final_equity = self.capital

        total_return = (
            final_equity / self.initial_capital - 1
        ) * 100

        if not equity.empty:

            running_peak = equity["Portfolio_Value"].cummax()

            drawdown = (
                equity["Portfolio_Value"] / running_peak
            ) - 1

            max_drawdown = drawdown.min() * 100

        else:
            max_drawdown = 0.0

        return {
            "initial_capital": self.initial_capital,
            "final_equity": final_equity,
            "total_return_pct": total_return,
            "max_drawdown_pct": max_drawdown,
            "total_trades": len(trades),
            "trades": trades,
            "equity_curve": equity
        }
