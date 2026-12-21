
import numpy as np
import pandas as pd


class FinancialFeatureEngineer:

    def __init__(self, data):

        self.data = data.copy()

        self.required_columns = [
            "Datetime",
            "Open",
            "High",
            "Low",
            "Close",
            "Volume"
        ]

    # 1. Validate input data
    def validate_data(self):

        missing = [
            column for column in self.required_columns
            if column not in self.data.columns
        ]

        if missing:
            raise ValueError(
                f"Missing required columns: {missing}"
            )

        if self.data.empty:
            raise ValueError("Input market data is empty.")

        self.data["Datetime"] = pd.to_datetime(
            self.data["Datetime"],
            utc=True,
            errors="coerce"
        )

        numeric_columns = [
            "Open", "High", "Low", "Close", "Volume"
        ]

        for column in numeric_columns:
            self.data[column] = pd.to_numeric(
                self.data[column],
                errors="coerce"
            )

        self.data = self.data.dropna(
            subset=[
                "Datetime", "Open", "High",
                "Low", "Close"
            ]
        )

        self.data = self.data.sort_values(
            "Datetime"
        ).drop_duplicates(
            subset=["Datetime"],
            keep="last"
        ).reset_index(drop=True)

        if len(self.data) < 50:
            raise ValueError(
                "At least 50 valid records are required."
            )

    # 2. Simple Moving Averages
    def calculate_moving_averages(self):

        for period in [10, 20, 50]:

            self.data[f"SMA_{period}"] = (
                self.data["Close"].rolling(
                    window=period
                ).mean()
            )

    # 3. Exponential Moving Averages
    def calculate_exponential_moving_averages(self):

        for period in [10, 20, 50]:

            self.data[f"EMA_{period}"] = (
                self.data["Close"].ewm(
                    span=period,
                    adjust=False
                ).mean()
            )

    # 4. Relative Strength Index
    def calculate_rsi(self, period=14):

        delta = self.data["Close"].diff()

        gain = delta.clip(lower=0)

        loss = -delta.clip(upper=0)

        average_gain = gain.ewm(
            alpha=1 / period,
            min_periods=period,
            adjust=False
        ).mean()

        average_loss = loss.ewm(
            alpha=1 / period,
            min_periods=period,
            adjust=False
        ).mean()

        rs = average_gain / average_loss

        self.data["RSI_14"] = (
            100 - (100 / (1 + rs))
        )

        self.data.loc[
            (average_loss == 0) & (average_gain > 0),
            "RSI_14"
        ] = 100

        self.data.loc[
            (average_gain == 0) & (average_loss > 0),
            "RSI_14"
        ] = 0

        self.data.loc[
            (average_gain == 0) & (average_loss == 0),
            "RSI_14"
        ] = 50

    # 5. Moving Average Convergence Divergence
    def calculate_macd(self):

        ema_12 = self.data["Close"].ewm(
            span=12,
            adjust=False
        ).mean()

        ema_26 = self.data["Close"].ewm(
            span=26,
            adjust=False
        ).mean()

        self.data["MACD"] = ema_12 - ema_26

        self.data["MACD_Signal"] = (
            self.data["MACD"].ewm(
                span=9,
                adjust=False
            ).mean()
        )

        self.data["MACD_Histogram"] = (
            self.data["MACD"] -
            self.data["MACD_Signal"]
        )

    # 6. Bollinger Bands
    def calculate_bollinger_bands(self, period=20):

        middle_band = self.data["Close"].rolling(
            window=period
        ).mean()

        standard_deviation = (
            self.data["Close"].rolling(
                window=period
            ).std()
        )

        self.data["BB_Middle"] = middle_band

        self.data["BB_Upper"] = (
            middle_band + (2 * standard_deviation)
        )

        self.data["BB_Lower"] = (
            middle_band - (2 * standard_deviation)
        )

    # 7. Rolling Volatility
    def calculate_volatility(self):

        returns = self.data["Close"].pct_change(
            fill_method=None
        )

        self.data["Volatility_10"] = (
            returns.rolling(window=10).std()
        )

        self.data["Volatility_20"] = (
            returns.rolling(window=20).std()
        )

    # 8. Price Momentum
    def calculate_momentum(self):

        for period in [10, 20]:

            self.data[f"Momentum_{period}"] = (
                self.data["Close"] -
                self.data["Close"].shift(period)
            )

    # 9. Volume Features
    def calculate_volume_features(self):

        self.data["Volume_SMA_20"] = (
            self.data["Volume"].rolling(
                window=20
            ).mean()
        )

        self.data["Volume_Ratio"] = (
            self.data["Volume"] /
            self.data["Volume_SMA_20"].replace(0, np.nan)
        )

    # 10. Generate all financial features
    def generate_features(self):

        self.validate_data()

        self.calculate_moving_averages()

        self.calculate_exponential_moving_averages()

        self.calculate_rsi()

        self.calculate_macd()

        self.calculate_bollinger_bands()

        self.calculate_volatility()

        self.calculate_momentum()

        self.calculate_volume_features()

        return self.data
