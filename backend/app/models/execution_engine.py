
from datetime import datetime, timezone


class SimulatedExecutionEngine:

    def __init__(self, initial_capital=10000):

        if initial_capital <= 0:
            raise ValueError("Initial capital must be positive.")

        self.initial_capital = initial_capital
        self.cash_balance = initial_capital

        self.positions = {}
        self.order_history = []

    # 1. Execute a simulated BUY order
    def execute_buy(self, symbol, price, quantity):

        if price <= 0 or quantity <= 0:
            raise ValueError(
                "Price and quantity must be positive."
            )

        order_value = price * quantity

        if order_value > self.cash_balance:
            raise ValueError(
                "Insufficient cash balance."
            )

        self.cash_balance -= order_value

        self.positions[symbol] = (
            self.positions.get(symbol, 0) + quantity
        )

        order = {
            "timestamp": datetime.now(timezone.utc),
            "symbol": symbol,
            "side": "BUY",
            "price": price,
            "quantity": quantity,
            "order_value": order_value,
            "status": "FILLED"
        }

        self.order_history.append(order)

        return order

    # 2. Execute a simulated SELL order
    def execute_sell(self, symbol, price, quantity):

        if price <= 0 or quantity <= 0:
            raise ValueError(
                "Price and quantity must be positive."
            )

        available_quantity = self.positions.get(
            symbol, 0
        )

        if quantity > available_quantity:
            raise ValueError(
                "Insufficient asset quantity."
            )

        order_value = price * quantity

        self.cash_balance += order_value

        remaining_quantity = (
            available_quantity - quantity
        )

        if remaining_quantity == 0:
            self.positions.pop(symbol)
        else:
            self.positions[symbol] = remaining_quantity

        order = {
            "timestamp": datetime.now(timezone.utc),
            "symbol": symbol,
            "side": "SELL",
            "price": price,
            "quantity": quantity,
            "order_value": order_value,
            "status": "FILLED"
        }

        self.order_history.append(order)

        return order

    # 3. Calculate account balance
    def get_account_summary(self, market_prices=None):

        market_prices = market_prices or {}

        position_value = sum(
            quantity * market_prices.get(symbol, 0)
            for symbol, quantity in self.positions.items()
        )

        return {
            "initial_capital": self.initial_capital,
            "cash_balance": self.cash_balance,
            "position_value": position_value,
            "total_equity": self.cash_balance + position_value,
            "open_positions": self.positions.copy(),
            "total_orders": len(self.order_history)
        }
