
import pandas as pd

from backend.app.data.feature_engineering import FinancialFeatureEngineer
from backend.app.data.data_storage import MarketDataStorage


class TradingDatasetBuilder:

    def __init__(self, symbol="BTC-USD", prediction_horizon=1):

        self.symbol = symbol
        self.prediction_horizon = prediction_horizon
        self.data = None

        self.feature_columns = [
            "SMA_10",
            "SMA_20",
            "SMA_50",
            "EMA_10",
            "EMA_20",
            "EMA_50",
            "RSI_14",
            "MACD",
            "MACD_Signal",
            "MACD_Histogram",
            "BB_Middle",
            "BB_Upper",
            "BB_Lower",
            "Volatility_10",
            "Volatility_20",
            "Momentum_10",
            "Momentum_20",
            "Volume_SMA_20",
            "Volume_Ratio"
        ]

    # 1. Load historical market data
    def load_market_data(self):

        storage = MarketDataStorage()

        try:
            self.data = storage.get_market_data(self.symbol)
        finally:
            storage.close()

        if self.data.empty:
            raise ValueError(
                f"No market data available for {self.symbol}"
            )

        print(
            f"Loaded {len(self.data)} historical records."
        )

    # 2. Generate financial indicators
    def generate_features(self):

        engineer = FinancialFeatureEngineer(self.data)

        self.data = engineer.generate_features()

        print("Financial features generated successfully.")

    # 3. Create prediction target
    def create_target(self):

        future_close = self.data["Close"].shift(
            -self.prediction_horizon
        )

        self.data["Future_Return"] = (
            future_close / self.data["Close"]
        ) - 1

        # 1 = price expected to increase
        # 0 = price expected to decrease or remain unchanged

        self.data["Target"] = (
            self.data["Future_Return"] > 0
        ).astype(int)

    # 4. Prepare ML dataset
    def prepare_dataset(self):

        self.load_market_data()

        self.generate_features()

        self.create_target()

        self.data = self.data.dropna(
            subset=self.feature_columns + ["Future_Return"]
        ).reset_index(drop=True)

        if self.data.empty:
            raise ValueError(
                "No valid records remain after dataset preparation."
            )

        print("\nDataset preparation completed.")

        print(
            f"Prepared records: {len(self.data)}"
        )

        print(
            f"Features: {len(self.feature_columns)}"
        )

        print(
            f"Positive targets: {(self.data['Target'] == 1).sum()}"
        )

        print(
            f"Negative targets: {(self.data['Target'] == 0).sum()}"
        )

        return self.data

    # 5. Separate features and target
    def get_features_and_target(self):

        if self.data is None:
            raise ValueError(
                "Run prepare_dataset() first."
            )

        X = self.data[self.feature_columns].copy()

        y = self.data["Target"].copy()

        return X, y
