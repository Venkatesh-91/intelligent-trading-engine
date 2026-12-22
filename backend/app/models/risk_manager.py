
class RiskManager:

    def __init__(
        self,
        initial_capital=10000,
        risk_per_trade=0.01,
        max_position_size=0.20,
        stop_loss_pct=0.02,
        take_profit_pct=0.04
    ):

        if initial_capital <= 0:
            raise ValueError("Capital must be positive.")

        if not 0 < risk_per_trade <= 1:
            raise ValueError("Invalid risk percentage.")

        if not 0 < max_position_size <= 1:
            raise ValueError("Invalid position limit.")

        if not 0 < stop_loss_pct < 1:
            raise ValueError("Invalid stop-loss percentage.")

        if not 0 < take_profit_pct < 1:
            raise ValueError("Invalid take-profit percentage.")

        self.initial_capital = initial_capital
        self.current_capital = initial_capital

        self.risk_per_trade = risk_per_trade
        self.max_position_size = max_position_size

        self.stop_loss_pct = stop_loss_pct
        self.take_profit_pct = take_profit_pct

    # 1. Calculate position size
    def calculate_position_size(self, entry_price):

        if entry_price <= 0:
            raise ValueError("Entry price must be positive.")

        risk_amount = (
            self.current_capital * self.risk_per_trade
        )

        stop_loss_distance = (
            entry_price * self.stop_loss_pct
        )

        quantity_by_risk = (
            risk_amount / stop_loss_distance
        )

        max_position_value = (
            self.current_capital * self.max_position_size
        )

        quantity_by_capital = (
            max_position_value / entry_price
        )

        quantity = min(
            quantity_by_risk,
            quantity_by_capital
        )

        return quantity

    # 2. Calculate stop-loss price
    def calculate_stop_loss(self, entry_price, side="BUY"):

        if entry_price <= 0:
            raise ValueError("Entry price must be positive.")

        if side == "BUY":
            return entry_price * (1 - self.stop_loss_pct)

        if side == "SELL":
            return entry_price * (1 + self.stop_loss_pct)

        raise ValueError("Side must be BUY or SELL.")

    # 3. Calculate take-profit price
    def calculate_take_profit(self, entry_price, side="BUY"):

        if entry_price <= 0:
            raise ValueError("Entry price must be positive.")

        if side == "BUY":
            return entry_price * (1 + self.take_profit_pct)

        if side == "SELL":
            return entry_price * (1 - self.take_profit_pct)

        raise ValueError("Side must be BUY or SELL.")

    # 4. Calculate maximum allowed position value
    def calculate_max_exposure(self):

        return (
            self.current_capital * self.max_position_size
        )
