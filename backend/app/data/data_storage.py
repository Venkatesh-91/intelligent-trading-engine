import pandas as pd

from backend.app.data.database import SessionLocal
from backend.app.data.market_data_model import MarketData


class MarketDataStorage:

    def __init__(self):
        self.session = SessionLocal()

    def close(self):
        self.session.close()

    def save_market_data(self, dataframe, symbol):

        records_saved = 0
        duplicates_skipped = 0

        try:
            existing_records = (
                self.session.query(MarketData.timestamp)
                .filter(MarketData.symbol == symbol)
                .all()
            )

            existing_timestamps = {
                record[0] for record in existing_records
            }

            for _, row in dataframe.iterrows():

                timestamp = (
                    pd.to_datetime(row["Datetime"], utc=True)
                    .tz_localize(None)
                    .to_pydatetime()
                )

                if timestamp in existing_timestamps:
                    duplicates_skipped += 1
                    continue

                market_record = MarketData(
                    symbol=symbol,
                    timestamp=timestamp,
                    open=float(row["Open"]),
                    high=float(row["High"]),
                    low=float(row["Low"]),
                    close=float(row["Close"]),
                    volume=float(row["Volume"])
                )

                self.session.add(market_record)

                existing_timestamps.add(timestamp)
                records_saved += 1

            self.session.commit()

            print(f"Successfully saved: {records_saved}")
            print(f"Duplicates skipped: {duplicates_skipped}")

            return records_saved, duplicates_skipped

        except Exception as error:
            self.session.rollback()
            raise RuntimeError(
                f"Error saving market data: {error}"
            ) from error                       
            
    def get_market_data(self, symbol):

        try:
            records = (
                self.session.query(MarketData)
                .filter(MarketData.symbol == symbol)
                .order_by(MarketData.timestamp.asc())
                .all()
            )

            dataframe = pd.DataFrame([
                {
                    "Datetime": record.timestamp,
                    "Open": record.open,
                    "High": record.high,
                    "Low": record.low,
                    "Close": record.close,
                    "Volume": record.volume
                }
                for record in records
            ])

            print(f"Retrieved {len(dataframe)} records for {symbol}.")

            return dataframe

        except Exception as error:
            print(f"Error retrieving market data: {error}")
            return pd.DataFrame()