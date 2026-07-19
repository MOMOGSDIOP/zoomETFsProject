import torch
from torch_geometric.data import Data

from backend.app.algo.src.config import MODEL_CONFIG
from backend.app.algo.src.gnn_model import ETFGraphModel


def test_gnn_forward_respects_configured_dimensions():
    graph = Data(
        x=torch.rand(3, MODEL_CONFIG["gnn_input_dim"]),
        edge_index=torch.tensor([[0, 1, 2], [1, 2, 0]], dtype=torch.long),
    )
    embeddings, correlations, mu, sigma = ETFGraphModel(
        MODEL_CONFIG["gnn_input_dim"], MODEL_CONFIG["gnn_hidden_dim"]
    )(graph)
    assert embeddings.shape == (3, MODEL_CONFIG["gnn_hidden_dim"])
    assert correlations.shape == (3, 3)
    assert mu.shape == sigma.shape == (3, 1)
