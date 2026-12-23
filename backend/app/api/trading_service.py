

from pathlib import Path

import joblib
import pandas as pd

from backend.app.analytics.performance_analyzer import PerformanceAnalyzer
from backend.app.data.data_storage import MarketDataStorage
from backend.app.data.feature_engineering import FinancialFeatureEngineer
from backend.app.models.adaptive_strategy import AdaptiveTradingStrategy
from backend.app.models.backtester import TradingBacktester
from backend.app.models.market_regime_detector import MarketRegimeDetector


class TradingService:

    def __init__(self, symbol="BTC-USD"):

        self.symbol = symbol
        self.model = None
        self.feature_columns = None

        backend_directory = Path(__file__).resolve().parents[2]

        self.model_path = (
            backend_directory
            / "saved_models"
            / f"{symbol.replace('-', '_')}_random_forest.joblib"
        )

    def load_model(self):

        if self.model is not None:
            return

        if not self.model_path.exists():
            raise FileNotFoundError(
                f"Trained model not found: {self.model_path}"
            )

        artifact = joblib.load(self.model_path)

        if not isinstance(artifact, dict):
            raise ValueError("Invalid model artifact.")

        if "model" not in artifact or "feature_columns" not in artifact:
            raise ValueError("Model artifact is missing required fields.")

        self.model = artifact["model"]
        self.feature_columns = artifact["feature_columns"]

    def load_market_data(self):

        storage = MarketDataStorage()

        try:
            data = storage.get_market_data(self.symbol)
        finally:
            storage.close()

        if data.empty:
            raise ValueError(
                f"No historical data available for {self.symbol}."
            )

        return data

    def generate_latest_analysis(self):

        self.load_model()

        market_data = self.load_market_data()

        # Generate financial indicators.
        engineer = FinancialFeatureEngineer(market_data)

        featured_data = engineer.generate_features()

        # Ensure the saved model receives the expected features.
        missing_features = [
            column
            for column in self.feature_columns
            if column not in featured_data.columns
        ]

        if missing_features:
            raise ValueError(
                f"Missing model features: {missing_features}"
            )

        valid_data = featured_data.dropna(
            subset=self.feature_columns
        ).copy()

        if valid_data.empty:
            raise ValueError("No valid feature records available.")

        latest_row = valid_data.iloc[-1]

        X_latest = valid_data[
            self.feature_columns
        ].tail(1)

        probabilities = self.model.predict_proba(X_latest)[0]

        classes = list(self.model.classes_)

        if 1 not in classes or 0 not in classes:
            raise ValueError(
                "Model must contain both prediction classes."
            )

        upward_probability = float(
            probabilities[classes.index(1)]
        )

        downward_probability = float(
            probabilities[classes.index(0)]
        )

        # Detect the latest market regime.
        regime_detector = MarketRegimeDetector(market_data)

        regime_data = regime_detector.detect_regimes()

        latest_regime = regime_data.iloc[-1]["Market_Regime"]

        # Generate adaptive trading signal.
        strategy = AdaptiveTradingStrategy()

        trading_signal = strategy.generate_signal(
            latest_regime,
            upward_probability
        )

        return {
            "symbol": self.symbol,
            "timestamp": str(latest_row["Datetime"]),
            "close_price": float(latest_row["Close"]),
            "market_regime": str(latest_regime),
            "upward_probability": upward_probability,
            "downward_probability": downward_probability,
            "prediction": (
                "UP" if upward_probability >= 0.5 else "DOWN"
            ),
            "trading_signal": trading_signal,
            "model": "RandomForestClassifier"
        }

    def run_backtest(
        self,
        initial_capital=10000,
        trading_fee=0.001
    ):

        self.load_model()

        market_data = self.load_market_data()

        # Generate financial features.
        engineer = FinancialFeatureEngineer(market_data)

        featured_data = engineer.generate_features()

        # Generate the next-candle return target.
        featured_data["Future_Return"] = (
            featured_data["Close"].shift(-1)
            / featured_data["Close"]
        ) - 1

        valid_data = featured_data.dropna(
            subset=self.feature_columns + ["Future_Return"]
        ).reset_index(drop=True)

        if len(valid_data) < 10:
            raise ValueError(
                "Insufficient data for backtesting."
            )

        # Chronological 80/20 split.
        split_index = int(len(valid_data) * 0.8)

        test_data = valid_data.iloc[split_index:].copy()

        if len(test_data) < 2:
            raise ValueError(
                "Insufficient test records."
            )

        # Generate predictions for the test period.
        X_test = test_data[self.feature_columns]

        probabilities = self.model.predict_proba(X_test)

        classes = list(self.model.classes_)

        if 1 not in classes or 0 not in classes:
            raise ValueError(
                "Model must support both prediction classes."
            )

        test_data["Upward_Probability"] = probabilities[
            :, classes.index(1)
        ]

        # Detect market regimes.
        regime_detector = MarketRegimeDetector(market_data)

        regime_data = regime_detector.detect_regimes()

        test_data["Datetime"] = pd.to_datetime(
            test_data["Datetime"],
            utc=True
        )

        regime_data["Datetime"] = pd.to_datetime(
            regime_data["Datetime"],
            utc=True
        )

        # Match regimes using timestamps.
        test_data = test_data.merge(
            regime_data[["Datetime", "Market_Regime"]],
            on="Datetime",
            how="left",
            validate="one_to_one"
        )

        if test_data["Market_Regime"].isna().any():
            raise ValueError(
                "Unable to match market regimes."
            )

        # Generate adaptive trading signals.
        strategy = AdaptiveTradingStrategy()

        test_data["Trading_Signal"] = test_data.apply(
            lambda row: strategy.generate_signal(
                row["Market_Regime"],
                float(row["Upward_Probability"])
            ),
            axis=1
        )

        # Execute historical simulation.
        backtester = TradingBacktester(
            initial_capital=initial_capital,
            trading_fee=trading_fee
        )

        results = backtester.run_backtest(test_data)

        # Calculate performance analytics.
        analyzer = PerformanceAnalyzer()

        metrics = analyzer.analyze(results)

        return {
            "symbol": self.symbol,
            "evaluation_period": "Chronological final 20%",
            "training_records": split_index,
            "testing_records": len(test_data),
            "initial_capital": results["initial_capital"],
            "final_equity": results["final_equity"],
            "total_return_pct": metrics["total_return_pct"],
            "max_drawdown_pct": metrics["max_drawdown_pct"],
            "total_order_executions": results["total_trades"],
            "performance": metrics,
            "trade_history": results["trades"].to_dict(
                orient="records"
            )
        }

