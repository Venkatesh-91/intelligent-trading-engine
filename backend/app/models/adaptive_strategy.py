
class AdaptiveTradingStrategy:

    def __init__(self):

        self.signals = {
            "BUY": "BUY",
            "SELL": "SELL",
            "HOLD": "HOLD"
        }

    # Generate a trading signal using market regime
    # and ML upward probability
    def generate_signal(
        self,
        market_regime,
        upward_probability
    ):

        if not 0 <= upward_probability <= 1:
            raise ValueError(
                "Probability must be between 0 and 1."
            )

        if market_regime == "UNKNOWN":
            return "HOLD"

        if market_regime == "HIGH_VOLATILITY":
            return "HOLD"

        if market_regime == "BULLISH":

            if upward_probability >= 0.55:
                return "BUY"

            return "HOLD"

        if market_regime == "BEARISH":

            if upward_probability <= 0.45:
                return "SELL"

            return "HOLD"

        if market_regime == "SIDEWAYS":

            if upward_probability >= 0.60:
                return "BUY"

            if upward_probability <= 0.40:
                return "SELL"

            return "HOLD"

        return "HOLD"

    # Generate signals for multiple market records
    def generate_signals(self, data):

        required_columns = [
            "Market_Regime",
            "Upward_Probability"
        ]

        missing = [
            column
            for column in required_columns
            if column not in data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        result = data.copy()

        result["Trading_Signal"] = result.apply(
            lambda row: self.generate_signal(
                row["Market_Regime"],
                row["Upward_Probability"]
            ),
            axis=1
        )

        return result
