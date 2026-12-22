
from backend.app.data.data_storage import MarketDataStorage
from backend.app.models.market_regime_detector import (
    MarketRegimeDetector
)


def test_market_regime_detection():

    storage = MarketDataStorage()

    try:
        data = storage.get_market_data("BTC-USD")
    finally:
        storage.close()

    detector = MarketRegimeDetector(data)

    result = detector.detect_regimes()

    print("\nMarket Regime Detection Results")
    print("--------------------------------")

    print("\nLatest Market Regime:")

    print(
        result[
            [
                "Datetime",
                "Close",
                "EMA_20",
                "EMA_50",
                "Market_Volatility",
                "Market_Regime"
            ]
        ].tail(10).to_string(index=False)
    )

    print("\nRegime Distribution:")

    print(
        result["Market_Regime"].value_counts()
    )

    assert "Market_Regime" in result.columns

    assert result["Market_Regime"].notna().all()

    print("\nMarket regime detection test passed!")


if __name__ == "__main__":

    test_market_regime_detection()
