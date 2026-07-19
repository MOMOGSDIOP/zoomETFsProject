import pandas as pd

from backend.app.algo.src.config import FEATURE_NAMES
from backend.app.algo.src.rating_model import ETFScoringEngine


def test_engine_initialization_uses_consistent_dimensions(sample_config):
    engine = ETFScoringEngine(sample_config)
    assert engine.semi_supervised_model.input_dim == len(FEATURE_NAMES)
    assert engine.gnn_model.gnn.in_channels == sample_config["gnn_input_dim"]


def test_engine_trains_and_predicts(sample_config, sample_etf_data):
    engine = ETFScoringEngine(sample_config)
    features = engine.feature_builder.transform(sample_etf_data)
    metrics = engine.train(features, pd.Series([0.2, 0.5, 0.8]), epochs=1)
    ratings = engine.predict(features)
    assert metrics["supervised_loss"] >= 0
    assert set(ratings["rating"]).issubset({"A+", "A", "B", "C", "D"})
