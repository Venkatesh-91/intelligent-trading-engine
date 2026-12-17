from app.data.market_data import MarketDataEngine
from app.data.data_preprocessor import MarketDataPreprocessor


# Fetch market data
engine = MarketDataEngine(symbol="BTC-USD")

raw_data = engine.fetch_data(
    period="1mo",
    interval="1h"
)

# Initialize preprocessing engine
preprocessor = MarketDataPreprocessor(raw_data)

# Execute preprocessing
processed_data, report = preprocessor.preprocess()

# Display results
print("\n========== PREPROCESSING REPORT ==========")

for key, value in report.items():
    print(f"{key}: {value}")

print("\n========== PROCESSED DATA ==========")

print(processed_data.head())

print("\n========== DATASET INFORMATION ==========")

print(processed_data.info())

print("\nPreprocessing completed successfully.")