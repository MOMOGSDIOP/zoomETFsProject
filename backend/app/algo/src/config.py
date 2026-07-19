"""Single source of truth for the ETF scoring subsystem."""

from copy import deepcopy
from typing import Any


DEFAULT_ETF_CATEGORIES = [
    "Equity",
    "Fixed Income",
    "Commodity",
    "Alternative",
    "Leveraged",
    "ESG",
]

RISK_PARAMETERS = {
    "max_ter": 0.05,
    "min_liquidity": 1_000_000,
    "volatility_bounds": {"low": 0.05, "high": 0.5},
    "max_drawdown": -0.4,
}

COLUMN_MAPPING = {
    "cost_score": "fundamentals.costs.ter",
    "tracking_error_score": "fundamentals.costs.trackingError",
    "liquidity_score": "fundamentals.liquidity.avgDailyVolume",
    "bid_ask_score": "fundamentals.liquidity.avgBidAskSpread",
    "market_impact_score": "fundamentals.liquidity.marketImpactScore",
    "volatility_30d": "riskAnalysis.volatility.30d",
    "max_drawdown_score": "riskAnalysis.drawdowns.maxDrawdown",
    "recovery_time_score": "riskAnalysis.drawdowns.recoveryTimeDays",
    "flow_score": "alternativeData.flows.30dNetFlow",
    "sentiment_news": "alternativeData.sentiment.newsSentiment",
    "sentiment_social": "alternativeData.sentiment.socialMediaSentiment",
    "analyst_consensus": "alternativeData.sentiment.analystConsensus",
    "factor_beta": "portfolio.characteristics.factorExposures.beta",
    "factor_size": "portfolio.characteristics.factorExposures.size",
    "factor_value": "portfolio.characteristics.factorExposures.value",
    "factor_momentum": "portfolio.characteristics.factorExposures.momentum",
    "factor_quality": "portfolio.characteristics.factorExposures.quality",
    "sampling_error_score": "replication.optimization.samplingError",
    "lending_revenue_score": "replication.lending.lendingRevenue",
    "institutional_score": "alternativeData.ownership.institutionalPercentage",
    "coverage_score": "replication.optimization.coverage",
    "basket_liquidity_score": "riskAnalysis.liquidityRisk.basketLiquidityScore",
    "fund_age_years": "metadata.creationDate",
}

REQUIRED_COLUMNS = list(dict.fromkeys(COLUMN_MAPPING.values()))
FEATURE_NAMES = [
    "cost_score",
    "tracking_error_score",
    "liquidity_score",
    "bid_ask_score",
    "market_impact_score",
    "volatility_30d",
    "max_drawdown_score",
    "recovery_time_score",
    "flow_score",
    "sentiment_news",
    "sentiment_social",
    "analyst_consensus",
    "factor_beta",
    "factor_size",
    "factor_value",
    "factor_momentum",
    "factor_quality",
    "sampling_error_score",
    "lending_revenue_score",
    "institutional_score",
    "coverage_score",
    "basket_liquidity_score",
    "ter_acceptable",
    "liquidity_acceptable",
    "fund_age_years",
]

GRAPH_CONFIG = {
    "normalize_features": True,
    "use_alternative_data": True,
    "use_temporal_features": True,
    "etf_features": [
        "fundamentals.priceData.currentPrice",
        "fundamentals.priceData.premiumDiscount",
        "fundamentals.costs.ter",
        "fundamentals.liquidity.avgDailyVolume",
        "fundamentals.liquidity.marketImpactScore",
        "riskAnalysis.volatility.annualized",
        "riskAnalysis.drawdowns.maxDrawdown",
        "riskAnalysis.drawdowns.recoveryTimeDays",
        "riskAnalysis.liquidityRisk.basketLiquidityScore",
        "fundamentals.costs.trackingError",
        "alternativeData.sentiment.newsSentiment",
        "alternativeData.sentiment.analystConsensus",
        "alternativeData.ownership.institutionalPercentage",
        "alternativeData.flows.30dNetFlow",
        "peerComparison.percentileRank.cost",
        "portfolio.characteristics.factorExposures.beta",
        "portfolio.characteristics.factorExposures.quality",
        "portfolio.characteristics.factorExposures.momentum",
        "replication.optimization.samplingError",
        "replication.lending.lendingRevenue",
    ],
    "asset_features": ["sector", "country"],
    "sectors": [
        "Technology",
        "Health Care",
        "Financials",
        "Consumer Discretionary",
        "Consumer Staples",
        "Industrials",
        "Energy",
        "Utilities",
        "Real Estate",
        "Materials",
        "Communication Services",
    ],
    "edge_attributes": ["weight", "contributionToTrackingError"],
}

MODEL_CONFIG = {
    "input_dim": len(FEATURE_NAMES),
    "gnn_input_dim": len(GRAPH_CONFIG["etf_features"]),
    "gnn_hidden_dim": 64,
    "combined_dim": len(GRAPH_CONFIG["etf_features"]) + 64,
    "hidden_layers": [256, 128, 64],
    "learning_rate": 1e-4,
    "dropout_rate": 0.3,
    "alpha": 0.7,
    "beta": 0.3,
    "batch_size": 64,
    "weight_decay": 1e-5,
}

VALIDATION_THRESHOLDS = {"required_fields": REQUIRED_COLUMNS}
FEATURE_FLAGS = {
    "USE_ALTERNATIVE_DATA": True,
    "USE_TEMPORAL_FEATURES": True,
    "ENABLE_STRESS_TESTING": True,
    "ENABLE_EXPLANATIONS": True,
}
STRESS_SCENARIOS = [
    {"name": "Market Crash", "type": "market_crash", "severity": 0.5},
    {"name": "Liquidity Shock", "type": "liquidity_shock", "factor": 0.3},
    {"name": "Interest Rate Hike", "type": "rate_increase", "increase": 0.02},
]
ADVANCED_SETTINGS = {
    "memory_safety_factor": 0.7,
    "shap_background_size": 50,
    "max_processing_time": 30,
}


def build_engine_config(overrides: dict[str, Any] | None = None) -> dict[str, Any]:
    """Return the complete, consistently shaped engine configuration."""
    config: dict[str, Any] = {
        **deepcopy(MODEL_CONFIG),
        "MODEL_CONFIG": deepcopy(MODEL_CONFIG),
        "RISK_PARAMETERS": deepcopy(RISK_PARAMETERS),
        "VALIDATION_THRESHOLDS": deepcopy(VALIDATION_THRESHOLDS),
        "REQUIRED_COLUMNS": list(REQUIRED_COLUMNS),
        "FEATURE_NAMES": list(FEATURE_NAMES),
        "GRAPH_CONFIG": deepcopy(GRAPH_CONFIG),
        "FEATURE_FLAGS": deepcopy(FEATURE_FLAGS),
        "stress_scenarios": deepcopy(STRESS_SCENARIOS),
    }
    if overrides:
        config.update(overrides)
    return config


def validate_configuration() -> None:
    if MODEL_CONFIG["input_dim"] != len(FEATURE_NAMES):
        raise ValueError("MODEL_CONFIG.input_dim must match FEATURE_NAMES")
    if MODEL_CONFIG["gnn_input_dim"] != len(GRAPH_CONFIG["etf_features"]):
        raise ValueError("MODEL_CONFIG.gnn_input_dim must match graph ETF features")
    if (
        MODEL_CONFIG["combined_dim"]
        != MODEL_CONFIG["gnn_input_dim"] + MODEL_CONFIG["gnn_hidden_dim"]
    ):
        raise ValueError("MODEL_CONFIG.combined_dim is inconsistent")


validate_configuration()
