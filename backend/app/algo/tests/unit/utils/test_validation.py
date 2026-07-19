import pandas as pd

from backend.app.algo.src.validation_utils import ETFValidator


def test_rating_validation_reports_global_metrics(sample_etf_data):
    data = sample_etf_data.copy()
    data["riskAnalysis.volatility.annualized"] = [0.1, 0.2, 0.3]
    ratings = pd.DataFrame({"normalized_score": [0.2, 0.5, 0.9]})
    result = ETFValidator(
        {"max_ter": 0.05, "volatility_bounds": {"low": 0.05, "high": 0.5}}
    ).validate_ratings(ratings, data)
    assert result["metrics"]["avg_score"] == 0.5333333333333333
    assert all(flag["is_valid"] for flag in result["validation_flags"])
