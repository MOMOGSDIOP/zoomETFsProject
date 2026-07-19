import pandas as pd
import pytest

from backend.app.algo.src.config import REQUIRED_COLUMNS, build_engine_config


@pytest.fixture
def sample_config():
    return build_engine_config({"batch_size": 2})


@pytest.fixture
def sample_etf_data():
    rows = []
    for index in range(3):
        row = {}
        for column in REQUIRED_COLUMNS:
            if column == "metadata.creationDate":
                row[column] = f"20{10 + index}-01-01"
            else:
                row[column] = float(index + 1)
        row["etfId"] = f"ETF-{index + 1}"
        row["fundamentals.costs.ter"] = 0.001 + index * 0.005
        row["fundamentals.liquidity.avgDailyVolume"] = 500_000 * (index + 1)
        rows.append(row)
    return pd.DataFrame(rows)


@pytest.fixture
def raw_etf_data(sample_etf_data):
    return sample_etf_data.to_dict("records")
