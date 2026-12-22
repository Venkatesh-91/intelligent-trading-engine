

import pandas as pd

from backend.app.data.data_storage import MarketDataStorage

from backend.app.models.market_regime_detector import (
    MarketRegimeDetector
)

from backend.app.models.adaptive_strategy import (
    AdaptiveTradingStrategy
)

from backend.app.models.model_trainer import (
    TradingModelTrainer
)


def test_trading_intelligence():

    print("\nLoading market data...")

    storage = MarketDataStorage()

    try:
        data = storage.get_market_data("BTC-USD")
    finally:
        storage.close()

    # Detect market regimes
    print("\nDetecting market regimes...")

    detector = MarketRegimeDetector(data)

    regime_data = detector.detect_regimes()

    # Train the ML model
    print("\nPreparing ML prediction model...")

    trainer = TradingModelTrainer(
        symbol="BTC-USD"
    )

    X, y, dataset = trainer.prepare_data()

    X_train, X_test, y_train, y_test = (
        trainer.split_data(X, y)
    )

    trainer.train_model(X_train, y_train)

    predictions, probabilities = trainer.evaluate_model(
        X_test,
        y_test
    )

    # Align regimes using timestamps
    regime_data["Datetime"] = pd.to_datetime(
        regime_data["Datetime"],
        utc=True
    )

    dataset_timestamps = pd.to_datetime(
        dataset["Datetime"].iloc[-len(X_test):],
        utc=True
    ).reset_index(drop=True)

    regime_lookup = regime_data.set_index(
        "Datetime"
    )["Market_Regime"]

    test_regimes = dataset_timestamps.map(
        regime_lookup
    )

    if test_regimes.isna().any():
        raise ValueError(
            "Some ML test timestamps have no matching market regime."
        )

    # Combine model predictions and regimes
    results = pd.DataFrame({
        "Datetime": dataset_timestamps,
        "Market_Regime": test_regimes,
        "Upward_Probability": probabilities[:, 1]
    })

    # Generate adaptive signals
    print("\nGenerating adaptive trading signals...")

    strategy = AdaptiveTradingStrategy()

    results = strategy.generate_signals(results)

    print("\nTrading Intelligence Results")
    print("----------------------------")

    print(
        results.tail(10).to_string(index=False)
    )

    print("\nMarket Regime Distribution")

    print(
        results["Market_Regime"].value_counts()
    )

    print("\nTrading Signal Distribution")

    print(
        results["Trading_Signal"].value_counts()
    )

    print("\nTrading intelligence integration test passed!")


if __name__ == "__main__":

    test_trading_intelligence()
