from backend.app.data.market_data import MarketDataEngine
from backend.app.data.data_storage import MarketDataStorage


def test_market_data_storage():

    # Fetch historical market data
    engine = MarketDataEngine(symbol="BTC-USD")
    dataframe = engine.fetch_data(period="1mo", interval="1h")

    # Initialize storage
    storage = MarketDataStorage()

    try:
        # Save data into SQLite
        storage.save_market_data(dataframe, "BTC-USD")

        # Retrieve stored data
        stored_data = storage.get_market_data("BTC-USD")

        print("\nFirst 5 stored records:")
        print(stored_data.head())

        print("\nTotal stored records:", len(stored_data))

    finally:
        storage.close()


if __name__ == "__main__":
    test_market_data_storage()