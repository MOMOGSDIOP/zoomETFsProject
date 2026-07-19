import pandas as pd

from backend.app.algo.src.config import FEATURE_NAMES
from backend.app.algo.src.etf_feature_builder import ETFFeatureBuilder


def test_feature_builder_has_stable_dimension_and_order(sample_etf_data):
    features = ETFFeatureBuilder().transform(sample_etf_data)
    assert list(features.columns) == FEATURE_NAMES
    assert features.shape == (3, 25)
    assert features.isna().sum().sum() == 0
    assert ((features >= 0) & (features <= 1)).all().all()


def test_feature_builder_uses_neutral_values_for_missing_optional_data():
    features = ETFFeatureBuilder().transform(pd.DataFrame([{"etfId": "minimal"}]))
    assert features.shape == (1, 25)
    assert features.isna().sum().sum() == 0
