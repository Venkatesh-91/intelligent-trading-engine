
import pandas as pd


class MarketRegimeDetector:

    def __init__(self, data):

        self.data = data.copy()

        self.required_columns = [
            "Datetime",
            "Close"
        ]

    # 1. Validate market data
    def validate_data(self):

        missing = [
            column
            for column in self.required_columns
            if column not in self.data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        if self.data.empty:
            raise ValueError("Market data is empty.")

        self.data["Close"] = pd.to_numeric(
            self.data["Close"],
            errors="coerce"
        )

        self.data = self.data.dropna(
            subset=["Close"]
        ).reset_index(drop=True)

        if len(self.data) < 100:
            raise ValueError(
                "At least 100 records are required."
            )

    # 2. Calculate trend indicators
    def calculate_trend(self):

        self.data["EMA_20"] = (
            self.data["Close"].ewm(
                span=20,
                adjust=False
            ).mean()
        )

        self.data["EMA_50"] = (
            self.data["Close"].ewm(
                span=50,
                adjust=False
            ).mean()
        )

        self.data["EMA_50_Slope"] = (
            self.data["EMA_50"].pct_change(periods=5)
        )

    # 3. Calculate market volatility
    def calculate_volatility(self):

        returns = self.data["Close"].pct_change(
            fill_method=None
        )

        self.data["Market_Volatility"] = (
            returns.rolling(window=20).std()
        )

        self.data["Volatility_Threshold"] = (
            self.data["Market_Volatility"]
            .rolling(window=100, min_periods=50)
            .quantile(0.75)
        )

    # 4. Detect market regime
    def classify_regime(self):

        regimes = []

        for _, row in self.data.iterrows():

            ema_20 = row["EMA_20"]
            ema_50 = row["EMA_50"]
            slope = row["EMA_50_Slope"]

            volatility = row["Market_Volatility"]
            threshold = row["Volatility_Threshold"]

            if pd.isna(volatility):
                regimes.append("UNKNOWN")
                continue

            if (
                pd.notna(threshold)
                and volatility > threshold
            ):
                regimes.append("HIGH_VOLATILITY")

            elif (
                ema_20 > ema_50
                and pd.notna(slope)
                and slope > 0
            ):
                regimes.append("BULLISH")

            elif (
                ema_20 < ema_50
                and pd.notna(slope)
                and slope < 0
            ):
                regimes.append("BEARISH")

            else:
                regimes.append("SIDEWAYS")

        self.data["Market_Regime"] = regimes

    # 5. Execute complete detection pipeline
    def detect_regimes(self):

        self.validate_data()

        self.calculate_trend()

        self.calculate_volatility()

        self.classify_regime()

        return self.data
