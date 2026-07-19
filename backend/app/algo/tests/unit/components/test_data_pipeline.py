import numpy as np
import pandas as pd

from backend.app.algo.src.data_pipeline import ETFDataPipeline


def test_data_pipeline_handles_missing_and_nested_values():
    data = pd.DataFrame(
        {
            "metrics": [{"price": 1.0}, {"price": None}, {"price": 3.0}],
            "category": ["A", None, "C"],
            "value": [1.0, np.inf, 3.0],
        }
    )
    processed = ETFDataPipeline().process(data)
    assert "metrics.price" in processed
    assert processed.isna().sum().sum() == 0
    assert np.isfinite(processed.to_numpy()).all()
