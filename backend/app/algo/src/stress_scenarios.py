from __future__ import annotations

from typing import Any

import pandas as pd
import torch

from backend.app.algo.src.etf_feature_builder import ETFFeatureBuilder


class ETFStressTester:
    def __init__(self, scenarios: list[dict[str, Any]]):
        self.scenarios = [dict(scenario) for scenario in scenarios]

    def apply_scenario(
        self, data: pd.DataFrame, scenario: dict[str, Any]
    ) -> pd.DataFrame:
        stressed = data.copy()
        scenario_type = scenario["type"]
        if scenario_type == "market_crash":
            severity = float(scenario.get("severity", 0.5))
            if "fundamentals.priceData.currentPrice" in stressed:
                stressed["fundamentals.priceData.currentPrice"] *= 1 - severity
            if "riskAnalysis.volatility.annualized" in stressed:
                stressed["riskAnalysis.volatility.annualized"] *= 1 + severity
        elif scenario_type == "liquidity_shock":
            factor = float(scenario.get("factor", 0.5))
            if "fundamentals.liquidity.avgDailyVolume" in stressed:
                stressed["fundamentals.liquidity.avgDailyVolume"] *= factor
            if "fundamentals.liquidity.marketImpactScore" in stressed:
                stressed["fundamentals.liquidity.marketImpactScore"] /= max(
                    factor, 1e-8
                )
        return stressed

    def run_all_scenarios(
        self,
        base_data: pd.DataFrame,
        feature_builder: ETFFeatureBuilder,
        model: torch.nn.Module,
        device: torch.device,
    ) -> dict[str, list]:
        results: dict[str, list] = {}
        model.eval()
        for scenario in self.scenarios:
            stressed = self.apply_scenario(base_data, scenario)
            features = feature_builder.transform(stressed)
            tensor = torch.tensor(features.values, dtype=torch.float32, device=device)
            with torch.no_grad():
                results[scenario["type"]] = model(tensor).cpu().numpy().tolist()
        return results
