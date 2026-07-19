import torch

from backend.app.algo.src.config import MODEL_CONFIG
from backend.app.algo.src.semi_supervised_model import ETFSemiSupervisedModel


def test_semi_supervised_model_supports_base_and_combined_inputs():
    model = ETFSemiSupervisedModel(
        input_dim=MODEL_CONFIG["input_dim"],
        combined_dim=MODEL_CONFIG["combined_dim"],
    )
    base_scores = model(torch.rand(2, MODEL_CONFIG["input_dim"]))
    combined_scores = model(
        torch.rand(2, MODEL_CONFIG["combined_dim"]), use_combined=True
    )
    assert base_scores.shape == combined_scores.shape == (2, 1)
