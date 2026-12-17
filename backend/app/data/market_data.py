import yfinance as yf
import pandas as pd


class MarketDataEngine:

    def __init__(self, symbol="BTC-USD"):
        self.symbol = symbol

    def fetch_data(self, period="1mo", interval="1h"):

        print(f"Fetching market data for {self.symbol}...")

        data = yf.download(
            self.symbol,
            period=period,
            interval=interval,
            auto_adjust=True,
            progress=False
        )

        if data.empty:
            raise ValueError("No market data received.")

        # Handle multi-level column names if returned
        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

        # Clean the dataset
        data = data.dropna()
        data = data.reset_index()

        print(f"Successfully fetched {len(data)} records.")

        return data


if __name__ == "__main__":

    engine = MarketDataEngine()

    market_data = engine.fetch_data()

    print("\nFirst 5 records:")
    print(market_data.head())

    print("\nDataset Information:")
    print(market_data.info())