from app.data.market_data import MarketDataEngine
from app.data.data_validator import MarketDataValidator


# Step 1: Fetch market data
engine = MarketDataEngine(symbol="BTC-USD")

data = engine.fetch_data(
    period="1mo",
    interval="1h"
)

# Step 2: Initialize validator
validator = MarketDataValidator(data)

# Step 3: Generate validation report
validator.display_report()