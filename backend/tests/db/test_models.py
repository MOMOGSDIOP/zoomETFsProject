from backend.app.models.ETF import ETF
from backend.app.models.ETFHistory import ETFHistory
from backend.app.models.user_model import User


def test_models_share_one_metadata_registry():
    assert User.metadata is ETF.metadata is ETFHistory.metadata
    assert {"users", "etfs", "etf_history"}.issubset(User.metadata.tables)
