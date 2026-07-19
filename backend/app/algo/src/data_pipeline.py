"""Reusable preprocessing pipeline for tabular ETF research data."""

import numpy as np
import pandas as pd
from sklearn.preprocessing import OrdinalEncoder, StandardScaler


class ETFDataPipeline:
    def __init__(self):
        self.encoder = OrdinalEncoder(
            handle_unknown="use_encoded_value", unknown_value=-1
        )
        self.scaler = StandardScaler()
        self.cat_cols: list[str] = []
        self.num_cols: list[str] = []

    def process(self, data: pd.DataFrame) -> pd.DataFrame:
        if not isinstance(data, pd.DataFrame):
            raise TypeError("data must be a pandas DataFrame")
        processed = self.flatten_nested_structures(data.copy())
        processed = self.add_temporal_features(processed)
        processed = self.handle_missing_values(processed)
        return self.process_numerical_features(processed)

    @staticmethod
    def flatten_nested_structures(data: pd.DataFrame) -> pd.DataFrame:
        flattened = data.copy()
        for column in list(flattened.columns):
            if flattened[column].map(lambda value: isinstance(value, dict)).any():
                expanded = pd.json_normalize(flattened[column]).set_axis(
                    flattened.index
                )
                expanded.columns = [f"{column}.{name}" for name in expanded.columns]
                flattened = flattened.drop(columns=column).join(expanded)
            elif flattened[column].map(lambda value: isinstance(value, list)).any():
                flattened[column] = flattened[column].map(
                    lambda value: "|".join(map(str, value))
                    if isinstance(value, list)
                    else value
                )
        return flattened

    def handle_missing_values(self, data: pd.DataFrame) -> pd.DataFrame:
        processed = data.replace([np.inf, -np.inf], np.nan).copy()
        self.num_cols = processed.select_dtypes(include=np.number).columns.tolist()
        self.cat_cols = processed.select_dtypes(exclude=np.number).columns.tolist()

        for column in self.num_cols:
            median = processed[column].median()
            processed[column] = processed[column].fillna(
                0.0 if pd.isna(median) else median
            )
        for column in self.cat_cols:
            processed[column] = processed[column].fillna("Unknown").astype(str)
        return processed

    def handle_missing_and_encoding(self, data: pd.DataFrame) -> pd.DataFrame:
        processed = self.handle_missing_values(data)
        if self.cat_cols:
            processed[self.cat_cols] = self.encoder.fit_transform(
                processed[self.cat_cols]
            )
        return processed

    def process_numerical_features(self, data: pd.DataFrame) -> pd.DataFrame:
        processed = data.copy()
        self.num_cols = processed.select_dtypes(include=np.number).columns.tolist()
        if self.num_cols:
            processed[self.num_cols] = self.scaler.fit_transform(
                processed[self.num_cols]
            )
        if self.cat_cols:
            processed[self.cat_cols] = self.encoder.fit_transform(
                processed[self.cat_cols]
            )
        return processed

    @staticmethod
    def add_temporal_features(data: pd.DataFrame) -> pd.DataFrame:
        processed = data.copy()
        if "date" in processed.columns:
            dates = pd.to_datetime(processed["date"], errors="coerce", utc=True)
            processed["days_since_inception"] = (
                pd.Timestamp.now(tz="UTC") - dates
            ).dt.days
        return processed
