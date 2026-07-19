from backend.app.algo.src.stress_scenarios import ETFStressTester


def test_stress_scenarios_do_not_mutate_source(sample_etf_data):
    data = sample_etf_data.copy()
    data["fundamentals.priceData.currentPrice"] = [100.0, 200.0, 300.0]
    data["riskAnalysis.volatility.annualized"] = [0.1, 0.2, 0.3]
    tester = ETFStressTester([{"type": "market_crash", "severity": 0.5}])
    stressed = tester.apply_scenario(data, tester.scenarios[0])
    assert stressed["fundamentals.priceData.currentPrice"].tolist() == [
        50.0,
        100.0,
        150.0,
    ]
    assert data["fundamentals.priceData.currentPrice"].tolist() == [100.0, 200.0, 300.0]
