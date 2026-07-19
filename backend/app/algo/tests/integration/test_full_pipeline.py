from backend.app.algo.src.rating_model import ETFScoringEngine


def test_complete_analysis_flow(sample_config, raw_etf_data):
    results = ETFScoringEngine(sample_config).run_full_analysis(raw_etf_data)
    assert results["data_stats"]["num_etfs"] == 3
    assert len(results["ratings"]) == 3
    assert results["model"] == "deterministic-feature-baseline"
