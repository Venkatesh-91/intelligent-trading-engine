import numpy as np
import pandas as pd


class MarketDataPreprocessor:

    REQUIRED_COLUMNS = [
        "Datetime", "Open", "High", "Low", "Close", "Volume"
    ]

    def __init__(self, data):

        self.data = data.copy()
        self.original_rows = len(data)
        self.report = {}

    # 1. Validate required columns
    def validate_columns(self):

        missing = [
            col for col in self.REQUIRED_COLUMNS
            if col not in self.data.columns
        ]

        if missing:
            raise ValueError(f"Missing required columns: {missing}")

    # 2. Convert data types
    def convert_data_types(self):

        self.data["Datetime"] = pd.to_datetime(
            self.data["Datetime"],
            utc=True,
            errors="coerce"
        )

        numeric_columns = [
            "Open", "High", "Low", "Close", "Volume"
        ]

        for col in numeric_columns:
            self.data[col] = pd.to_numeric(
                self.data[col],
                errors="coerce"
            )

    # 3. Handle missing values
    def handle_missing_values(self):

        before = len(self.data)

        self.data = self.data.dropna(
            subset=["Datetime", "Open", "High", "Low", "Close"]
        )

        removed = before - len(self.data)

        self.report["missing_price_rows_removed"] = removed

        # Preserve zero-volume records.
        # Missing volume is not automatically replaced.
        self.report["missing_volume_records"] = int(
            self.data["Volume"].isna().sum()
        )

    # 4. Remove duplicate timestamps
    def remove_duplicates(self):

        before = len(self.data)

        self.data = self.data.drop_duplicates(
            subset=["Datetime"],
            keep="last"
        )

        removed = before - len(self.data)

        self.report["duplicate_records_removed"] = removed

    # 5. Sort timestamps
    def sort_data(self):

        self.data = self.data.sort_values(
            by="Datetime"
        ).reset_index(drop=True)

    # 6. Validate price relationships
    def validate_prices(self):

        invalid = (
            (self.data["Open"] <= 0) |
            (self.data["High"] <= 0) |
            (self.data["Low"] <= 0) |
            (self.data["Close"] <= 0) |
            (self.data["High"] < self.data["Low"]) |
            (self.data["High"] < self.data["Open"]) |
            (self.data["High"] < self.data["Close"]) |
            (self.data["Low"] > self.data["Open"]) |
            (self.data["Low"] > self.data["Close"])
        )

        invalid_count = int(invalid.sum())

        self.report["invalid_price_records_removed"] = invalid_count

        self.data = self.data.loc[~invalid].copy()

    # 7. Calculate percentage returns
    def calculate_returns(self):

        self.data["Returns"] = (
            self.data["Close"].pct_change(fill_method=None)
        )

    # 8. Calculate logarithmic returns
    def calculate_log_returns(self):

        self.data["Log_Returns"] = np.log(
            self.data["Close"] /
            self.data["Close"].shift(1)
        )

    # 9. Calculate candle features
    def calculate_candle_features(self):

        self.data["Candle_Body"] = (
            self.data["Close"] - self.data["Open"]
        )

        self.data["Price_Range"] = (
            self.data["High"] - self.data["Low"]
        )

        self.data["Upper_Wick"] = (
            self.data["High"] -
            self.data[["Open", "Close"]].max(axis=1)
        )

        self.data["Lower_Wick"] = (
            self.data[["Open", "Close"]].min(axis=1) -
            self.data["Low"]
        )

    # 10. Detect statistical outliers
    def detect_outliers(self):

        returns = self.data["Returns"].dropna()

        if len(returns) < 2:
            self.report["outlier_returns"] = 0
            return

        q1 = returns.quantile(0.25)
        q3 = returns.quantile(0.75)

        iqr = q3 - q1

        lower_bound = q1 - 3 * iqr
        upper_bound = q3 + 3 * iqr

        outliers = (
            (returns < lower_bound) |
            (returns > upper_bound)
        )

        self.data["Is_Outlier"] = False

        self.data.loc[
            outliers.index[outliers],
            "Is_Outlier"
        ] = True

        self.report["outlier_returns"] = int(outliers.sum())

    # 11. Generate preprocessing report
    def generate_report(self):

        self.report["original_records"] = self.original_rows

        self.report["processed_records"] = len(self.data)

        self.report["records_removed"] = (
            self.original_rows - len(self.data)
        )

        self.report["final_missing_values"] = (
            self.data.isna().sum().to_dict()
        )

        self.report["chronological_order"] = (
            self.data["Datetime"].is_monotonic_increasing
        )

        return self.report

    # 12. Execute complete pipeline
    def preprocess(self):

        self.validate_columns()

        self.convert_data_types()

        self.handle_missing_values()

        self.remove_duplicates()

        self.sort_data()

        self.validate_prices()

        self.calculate_returns()

        self.calculate_log_returns()

        self.calculate_candle_features()

        self.detect_outliers()

        self.generate_report()

        return self.data, self.report