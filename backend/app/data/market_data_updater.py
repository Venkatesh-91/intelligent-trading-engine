from datetime import timedelta

import pandas as pd

from backend.app.data.market_data import MarketDataEngine
from backend.app.data.data_storage import MarketDataStorage


class MarketDataUpdater:

    def __init__(self, symbol="BTC-USD", interval="1h"):
        self.symbol = symbol
        self.interval = interval

    def update_market_data(self):

        storage = MarketDataStorage()

        try:
            # Step 1: Retrieve existing market data
            existing_data = storage.get_market_data(self.symbol)

            if existing_data.empty:
                raise ValueError(
                    "No historical data found. "
                    "Initialize the database first."
                )

            # Step 2: Identify the latest stored candle
            latest_timestamp = pd.to_datetime(
                existing_data["Datetime"],
                utc=True
            ).max()

            print(f"\nLatest stored candle: {latest_timestamp}")

            # Step 3: Create a two-hour overlap
            start_timestamp = (
                latest_timestamp - timedelta(hours=2)
            )

            print(f"Fetching data from: {start_timestamp}")

            # Step 4: Fetch recent market data
            engine = MarketDataEngine(self.symbol)

            new_data = engine.fetch_data(
                interval=self.interval,
                start=start_timestamp
            )

            # Step 5: Store new records
            records_saved, duplicates_skipped = storage.save_market_data(
                new_data,
                self.symbol
            )

            # Step 6: Display update summary
            print("\nUpdate Summary")
            print("-------------------------")
            print(f"New records saved: {records_saved}")
            print(f"Duplicates skipped: {duplicates_skipped}")
            print("\nMarket data update completed!")

        finally:
            storage.close()


if __name__ == "__main__":

    updater = MarketDataUpdater(
        symbol="BTC-USD",
        interval="1h"
    )

    updater.update_market_data()