"""Coherent training and scoring facade for the experimental ETF models."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from pandas import json_normalize
from torch.utils.data import DataLoader, TensorDataset

from backend.app.algo.src.config import FEATURE_NAMES, build_engine_config
from backend.app.algo.src.etf_feature_builder import ETFFeatureBuilder
from backend.app.algo.src.gnn_model import ETFGraphModel
from backend.app.algo.src.monitoring import ETFSystemMonitor
from backend.app.algo.src.semi_supervised_model import ETFSemiSupervisedModel


class ETFScoringEngine:
    """Train neural research models and provide deterministic baseline ratings."""

    RATING_THRESHOLDS = ((0.9, "A+"), (0.8, "A"), (0.6, "B"), (0.4, "C"), (0.0, "D"))

    def __init__(self, config: dict[str, Any] | None = None):
        self.config = build_engine_config(config)
        self._validate_config()
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.monitor = ETFSystemMonitor()
        self.feature_builder = ETFFeatureBuilder(self.config)
        self.semi_supervised_model = ETFSemiSupervisedModel(
            input_dim=self.config["input_dim"],
            dropout_rate=self.config["dropout_rate"],
            combined_dim=self.config["combined_dim"],
        ).to(self.device)
        self.gnn_model = ETFGraphModel(
            input_dim=self.config["gnn_input_dim"],
            hidden_dim=self.config["gnn_hidden_dim"],
        ).to(self.device)
        self.optimizer = torch.optim.AdamW(
            [*self.semi_supervised_model.parameters(), *self.gnn_model.parameters()],
            lr=self.config["learning_rate"],
            weight_decay=self.config["weight_decay"],
        )
        self.loss_fn = nn.MSELoss()

    def _validate_config(self) -> None:
        required = {
            "input_dim",
            "gnn_input_dim",
            "gnn_hidden_dim",
            "combined_dim",
            "learning_rate",
            "dropout_rate",
            "batch_size",
            "weight_decay",
        }
        missing = sorted(required - self.config.keys())
        if missing:
            raise ValueError(f"Missing engine configuration: {', '.join(missing)}")
        if self.config["input_dim"] != len(FEATURE_NAMES):
            raise ValueError("input_dim does not match the feature contract")
        graph_features = self.config["GRAPH_CONFIG"]["etf_features"]
        if self.config["gnn_input_dim"] != len(graph_features):
            raise ValueError("gnn_input_dim does not match graph features")

    def train(
        self, features: pd.DataFrame, targets: pd.Series, epochs: int = 10
    ) -> dict[str, float]:
        if epochs < 1:
            raise ValueError("epochs must be positive")
        self._validate_features(features)
        if len(features) != len(targets) or features.empty:
            raise ValueError(
                "features and targets must be non-empty and have equal length"
            )

        x_tensor = torch.tensor(
            features.values, dtype=torch.float32, device=self.device
        )
        y_tensor = torch.tensor(
            targets.values, dtype=torch.float32, device=self.device
        ).reshape(-1, 1)
        loader = DataLoader(
            TensorDataset(x_tensor, y_tensor),
            batch_size=min(self.config["batch_size"], len(features)),
            shuffle=True,
        )

        self.semi_supervised_model.train()
        final_loss = 0.0
        for _ in range(epochs):
            for batch_x, batch_y in loader:
                self.optimizer.zero_grad()
                predictions = self.semi_supervised_model(batch_x)
                loss = self.loss_fn(predictions, batch_y)
                loss.backward()
                self.optimizer.step()
                final_loss = float(loss.detach().cpu())
        return {"supervised_loss": final_loss}

    def predict(self, features: pd.DataFrame) -> pd.DataFrame:
        self._validate_features(features)
        self.semi_supervised_model.eval()
        tensor = torch.tensor(features.values, dtype=torch.float32, device=self.device)
        with torch.no_grad():
            scores = self.semi_supervised_model(tensor).cpu().numpy().reshape(-1)
        normalized = np.clip(scores, 0.0, 1.0)
        return self._rating_frame(normalized, features.index)

    def score_baseline(self, raw_etf_data: list[dict[str, Any]]) -> pd.DataFrame:
        """Produce stable ratings without pretending an untrained model is predictive."""
        if not raw_etf_data:
            raise ValueError("At least one ETF is required")
        flattened = json_normalize(raw_etf_data, sep=".")
        features = self.feature_builder.transform(flattened)
        scores = features.mean(axis=1).clip(0.0, 1.0).to_numpy()
        identifiers = flattened.get("etfId", pd.Series(range(len(flattened)))).astype(
            str
        )
        return self._rating_frame(scores, identifiers)

    def run_full_analysis(self, raw_etf_data: list[dict[str, Any]]) -> dict[str, Any]:
        ratings = self.score_baseline(raw_etf_data)
        return {
            "ratings": ratings.to_dict("records"),
            "data_stats": {
                "num_etfs": len(ratings),
                "avg_score": float(ratings["normalized_score"].mean()),
            },
            "model": "deterministic-feature-baseline",
        }

    def evaluate(self, features: pd.DataFrame, targets: pd.Series) -> dict[str, float]:
        predictions = self.predict(features)["normalized_score"].to_numpy()
        expected = targets.to_numpy(dtype=float)
        return {
            "MSE": float(np.mean((predictions - expected) ** 2)),
            "MAE": float(np.mean(np.abs(predictions - expected))),
        }

    def save(self, path: str | Path) -> None:
        torch.save(
            {
                "model_state": self.semi_supervised_model.state_dict(),
                "gnn_state": self.gnn_model.state_dict(),
                "optimizer_state": self.optimizer.state_dict(),
                "config": self.config,
            },
            path,
        )

    def load(self, path: str | Path) -> None:
        state = torch.load(path, map_location=self.device, weights_only=False)
        self.semi_supervised_model.load_state_dict(state["model_state"])
        self.gnn_model.load_state_dict(state["gnn_state"])
        self.optimizer.load_state_dict(state["optimizer_state"])

    @staticmethod
    def _rating(score: float) -> str:
        return next(
            label
            for threshold, label in ETFScoringEngine.RATING_THRESHOLDS
            if score >= threshold
        )

    @classmethod
    def _rating_frame(cls, scores: np.ndarray, identifiers: Any) -> pd.DataFrame:
        return pd.DataFrame(
            {
                "etf_id": list(identifiers),
                "normalized_score": scores.astype(float),
                "rating": [cls._rating(float(score)) for score in scores],
            }
        )

    def _validate_features(self, features: pd.DataFrame) -> None:
        if list(features.columns) != FEATURE_NAMES:
            raise ValueError("features must follow the canonical 25-column order")
        if features.isna().any().any():
            raise ValueError("features cannot contain NaN values")
