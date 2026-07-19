from __future__ import annotations

import numpy as np
import pandas as pd

from backend.app.algo.src.config import FEATURE_NAMES, REQUIRED_COLUMNS, RISK_PARAMETERS


class ETFFeatureBuilder:
    def __init__(self, config: dict | None = None):
        config = config or {}
        self.required_columns = config.get("REQUIRED_COLUMNS", REQUIRED_COLUMNS)
        self.risk_params = config.get("RISK_PARAMETERS", RISK_PARAMETERS)

    def transform(self, etf_data: pd.DataFrame) -> pd.DataFrame:
        data = etf_data.copy()
        features = pd.DataFrame(index=data.index)

        features["cost_score"] = 1 - self._normalize(
            self._numeric(data, "fundamentals.costs.ter")
        )
        features["tracking_error_score"] = 1 - self._normalize(
            self._numeric(data, "fundamentals.costs.trackingError")
        )
        volume = self._numeric(data, "fundamentals.liquidity.avgDailyVolume").clip(
            lower=0
        )
        features["liquidity_score"] = self._normalize(np.log1p(volume))
        features["bid_ask_score"] = 1 - self._normalize(
            self._numeric(data, "fundamentals.liquidity.avgBidAskSpread")
        )
        features["market_impact_score"] = 1 - self._normalize(
            self._numeric(data, "fundamentals.liquidity.marketImpactScore")
        )
        features["volatility_30d"] = 1 - self._normalize(
            self._numeric(data, "riskAnalysis.volatility.30d")
        )
        features["max_drawdown_score"] = 1 - self._normalize(
            self._numeric(data, "riskAnalysis.drawdowns.maxDrawdown").abs()
        )
        features["recovery_time_score"] = 1 - self._normalize(
            self._numeric(data, "riskAnalysis.drawdowns.recoveryTimeDays")
        )
        flows = self._numeric(data, "alternativeData.flows.30dNetFlow")
        features["flow_score"] = self._normalize(
            np.sign(flows) * np.log1p(np.abs(flows))
        )
        features["sentiment_news"] = self._normalize(
            self._numeric(data, "alternativeData.sentiment.newsSentiment")
        )
        features["sentiment_social"] = self._normalize(
            self._numeric(data, "alternativeData.sentiment.socialMediaSentiment")
        )
        features["analyst_consensus"] = self._normalize(
            self._numeric(data, "alternativeData.sentiment.analystConsensus")
        )

        for factor in ["beta", "size", "value", "momentum", "quality"]:
            source = f"portfolio.characteristics.factorExposures.{factor}"
            features[f"factor_{factor}"] = self._normalize(self._numeric(data, source))

        features["sampling_error_score"] = 1 - self._normalize(
            self._numeric(data, "replication.optimization.samplingError")
        )
        features["lending_revenue_score"] = self._normalize(
            self._numeric(data, "replication.lending.lendingRevenue")
        )
        features["institutional_score"] = self._normalize(
            self._numeric(data, "alternativeData.ownership.institutionalPercentage")
        )
        features["coverage_score"] = self._normalize(
            self._numeric(data, "replication.optimization.coverage")
        )
        features["basket_liquidity_score"] = self._normalize(
            self._numeric(data, "riskAnalysis.liquidityRisk.basketLiquidityScore")
        )
        features["ter_acceptable"] = (
            self._numeric(data, "fundamentals.costs.ter") <= self.risk_params["max_ter"]
        ).astype(float)
        features["liquidity_acceptable"] = (
            volume >= self.risk_params["min_liquidity"]
        ).astype(float)

        creation_dates = pd.to_datetime(
            data.get("metadata.creationDate"), errors="coerce", utc=True
        )
        if creation_dates is None:
            features["fund_age_years"] = 0.5
        else:
            age = (pd.Timestamp.now(tz="UTC") - creation_dates).dt.days.clip(
                lower=0
            ) / 365.25
            features["fund_age_years"] = self._normalize(age)

        return features.reindex(columns=FEATURE_NAMES).fillna(0.5).astype(float)

    def validate_input(self, data: pd.DataFrame) -> None:
        missing = [
            column for column in self.required_columns if column not in data.columns
        ]
        if missing:
            raise ValueError(f"Missing ETF fields: {', '.join(missing)}")

    @staticmethod
    def _numeric(data: pd.DataFrame, column: str) -> pd.Series:
        if column not in data:
            return pd.Series(np.nan, index=data.index, dtype=float)
        return pd.to_numeric(data[column], errors="coerce").replace(
            [np.inf, -np.inf], np.nan
        )

    @staticmethod
    def _normalize(series: pd.Series) -> pd.Series:
        if series.empty:
            return pd.Series(index=series.index, dtype=float)
        numeric = pd.to_numeric(series, errors="coerce").replace(
            [np.inf, -np.inf], np.nan
        )
        if numeric.notna().sum() == 0:
            return pd.Series(0.5, index=numeric.index, dtype=float)
        numeric = numeric.fillna(numeric.median())
        minimum, maximum = numeric.min(), numeric.max()
        if np.isclose(maximum, minimum):
            return pd.Series(0.5, index=numeric.index, dtype=float)
        return ((numeric - minimum) / (maximum - minimum)).clip(0, 1)
