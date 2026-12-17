import pandas as pd
import numpy as np


class MarketDataValidator:

    REQUIRED_COLUMNS = [
        "Open",
        "High",
        "Low",
        "Close",
        "Volume"
    ]

    def __init__(self, data):
        self.data = data.copy()
        self.report = {}

    def validate_columns(self):

        missing_columns = [
            col for col in self.REQUIRED_COLUMNS
            if col not in self.data.columns
        ]

        self.report["missing_columns"] = missing_columns

        return len(missing_columns) == 0

    def check_missing_values(self):

        missing = self.data.isnull().sum()

        self.report["missing_values"] = missing.to_dict()

        return int(missing.sum())

    def check_duplicates(self):

        timestamp_col = self._get_timestamp_column()

        if timestamp_col:
            duplicates = self.data[timestamp_col].duplicated().sum()
        else:
            duplicates = self.data.duplicated().sum()

        self.report["duplicate_records"] = int(duplicates)

        return int(duplicates)

    def check_invalid_prices(self):

        price_columns = [
            "Open", "High", "Low", "Close"
        ]

        invalid = {}

        for col in price_columns:

            values = pd.to_numeric(
                self.data[col],
                errors="coerce"
            )

            invalid[col] = int(
                ((values <= 0) | ~np.isfinite(values)).sum()
            )

        self.report["invalid_prices"] = invalid

        return invalid

    def check_ohlc_consistency(self):

        high_invalid = (
            self.data["High"] <
            self.data[["Open", "Low", "Close"]].max(axis=1)
        )

        low_invalid = (
            self.data["Low"] >
            self.data[["Open", "High", "Close"]].min(axis=1)
        )

        invalid_count = int(
            (high_invalid | low_invalid).sum()
        )

        self.report["ohlc_inconsistencies"] = invalid_count

        return invalid_count

    def check_volume(self):

        volume = pd.to_numeric(
            self.data["Volume"],
            errors="coerce"
        )

        zero_volume = int((volume == 0).sum())
        negative_volume = int((volume < 0).sum())

        self.report["zero_volume_records"] = zero_volume
        self.report["negative_volume_records"] = negative_volume

        return zero_volume, negative_volume

    def _get_timestamp_column(self):

        for column in ["Datetime", "Date"]:
            if column in self.data.columns:
                return column

        return None

    def generate_report(self):

        if not self.validate_columns():

            self.report["status"] = "FAILED"
            return self.report

        self.check_missing_values()
        self.check_duplicates()
        self.check_invalid_prices()
        self.check_ohlc_consistency()
        self.check_volume()

        timestamp_col = self._get_timestamp_column()

        if timestamp_col:

            timestamps = pd.to_datetime(
                self.data[timestamp_col],
                errors="coerce"
            )

            self.report["invalid_timestamps"] = int(
                timestamps.isna().sum()
            )

            self.report["chronological_order"] = bool(
                timestamps.is_monotonic_increasing
            )

        self.report["total_records"] = len(self.data)

        invalid_price_count = sum(
            self.report["invalid_prices"].values()
        )

        critical_errors = (
            self.report["missing_values"] and
            any(self.report["missing_values"].values())
        ) or (
            self.report["duplicate_records"] > 0
        ) or (
            invalid_price_count > 0
        ) or (
            self.report["ohlc_inconsistencies"] > 0
        )

        self.report["status"] = (
            "FAILED" if critical_errors else "PASSED"
        )

        return self.report

    def display_report(self):

        report = self.generate_report()

        print("\n========== MARKET DATA VALIDATION ==========")

        for key, value in report.items():

            print(f"{key}: {value}")

        print("============================================")


