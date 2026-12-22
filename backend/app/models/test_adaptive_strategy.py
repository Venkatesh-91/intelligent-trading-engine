
import pandas as pd

from backend.app.models.adaptive_strategy import (
    AdaptiveTradingStrategy
)


def test_adaptive_strategy():

    strategy = AdaptiveTradingStrategy()

    test_data = pd.DataFrame({

        "Market_Regime": [
            "BULLISH",
            "BEARISH",
            "SIDEWAYS",
            "HIGH_VOLATILITY",
            "UNKNOWN",
            "BULLISH",
            "BEARISH",
            "SIDEWAYS"
        ],

        "Upward_Probability": [
            0.75,
            0.25,
            0.70,
            0.80,
            0.50,
            0.50,
            0.50,
            0.30
        ]
    })

    results = strategy.generate_signals(test_data)

    print("\nAdaptive Strategy Results")
    print("-------------------------")

    print(results.to_string(index=False))

    print("\nSignal Distribution")

    print(
        results["Trading_Signal"].value_counts()
    )

    expected_signals = [
        "BUY",
        "SELL",
        "BUY",
        "HOLD",
        "HOLD",
        "HOLD",
        "HOLD",
        "SELL"
    ]

    assert results["Trading_Signal"].tolist() == expected_signals

    print("\nAdaptive strategy test passed!")


if __name__ == "__main__":

    test_adaptive_strategy()
