from backend.app.algo.src.explanations import ETFExplanationGenerator


def test_dynamic_explanation_thresholds(sample_etf_data):
    data = sample_etf_data.copy()
    data["riskAnalysis.volatility.annualized"] = [0.1, 0.2, 0.3]
    thresholds = ETFExplanationGenerator().compute_dynamic_thresholds(data)
    assert thresholds["ter_low"] < thresholds["ter_high"]
    assert thresholds["volatility_low"] < thresholds["volatility_high"]
