
import yfinance as yf
import pandas as pd


class MarketDataEngine:

    def __init__(self, symbol="BTC-USD"):
        self.symbol = symbol

    def fetch_data(
        self,
        period="1mo",
        interval="1h",
        start=None,
        end=None
    ):

        print(f"Fetching market data for {self.symbol}...")

        download_params = {
            "tickers": self.symbol,
            "interval": interval,
            "auto_adjust": True,
            "progress": False
        }

        if start is not None:
            download_params["start"] = start

            if end is not None:
                download_params["end"] = end
        else:
            download_params["period"] = period

        data = yf.download(**download_params)

        if data.empty:
            raise ValueError("No market data received.")

        if isinstance(data.columns, pd.MultiIndex):
            data.columns = data.columns.get_level_values(0)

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