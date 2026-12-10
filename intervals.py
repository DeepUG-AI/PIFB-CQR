"""Historical five-fold calibration at the canonical PIFB centers."""
from __future__ import annotations
from typing import Any
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import RobustScaler
from features import physics_view

LEVELS = (0.90, 0.95)


def context(raw, center, mode):
    if mode != "physics":
        raise ValueError("The published interval model uses physics context")
    center = np.asarray(center, float).reshape(-1, 1)
    return np.column_stack((physics_view(raw), center, np.log1p(np.abs(center))))


def conformal_quantile(values: np.ndarray, nominal: float) -> float:
    values = np.sort(np.asarray(values, float))
    rank = int(np.ceil((len(values) + 1) * nominal))
    rank = min(max(rank, 1), len(values))
    return float(values[rank - 1])

def make_model(spec: dict[str, Any], nominal: float, seed: int):
    return make_pipeline(
        RobustScaler(),
        HistGradientBoostingRegressor(
            loss="quantile",
            quantile=float(nominal),
            learning_rate=0.035,
            max_iter=280,
            max_leaf_nodes=int(spec["max_leaf_nodes"]),
            min_samples_leaf=int(spec["min_samples_leaf"]),
            l2_regularization=float(spec["l2_regularization"]),
            random_state=seed,
        ),
    )


def interval_score(y: np.ndarray, lower: np.ndarray, upper: np.ndarray, nominal: float) -> np.ndarray:
    alpha = 1.0 - float(nominal)
    return (
        upper - lower
        + (2.0 / alpha) * np.maximum(lower - y, 0.0)
        + (2.0 / alpha) * np.maximum(y - upper, 0.0)
    )

def deploy_radii(
    raw_train: np.ndarray,
    y_train: np.ndarray,
    center_train: np.ndarray,
    raw_query: np.ndarray,
    center_query: np.ndarray,
    assignments: np.ndarray,
    spec: dict[str, Any],
    seed: int,
) -> dict[str, dict[float, np.ndarray]]:
    residual = np.abs(y_train - center_train)
    train_design = context(raw_train, center_train, str(spec["context"]))
    query_design = context(raw_query, center_query, str(spec["context"]))
    adaptive: dict[float, list[np.ndarray]] = {level: [] for level in LEVELS}
    standard: dict[float, list[np.ndarray]] = {level: [] for level in LEVELS}
    for fold in sorted(np.unique(assignments).tolist()):
        calibration = np.flatnonzero(assignments == fold)
        fitting = np.flatnonzero(assignments != fold)
        for nominal in LEVELS:
            model = make_model(spec, nominal, seed + int(fold) * 1009 + int(nominal * 100))
            model.fit(train_design[fitting], residual[fitting])
            local_cal = np.maximum(np.asarray(model.predict(train_design[calibration]), float), 0.0)
            local_query = np.maximum(np.asarray(model.predict(query_design), float), 0.0)
            global_radius = conformal_quantile(residual[fitting], nominal)
            fraction = float(spec["local_fraction"])
            base_cal = fraction * local_cal + (1.0 - fraction) * global_radius
            base_query = fraction * local_query + (1.0 - fraction) * global_radius
            correction = conformal_quantile(residual[calibration] - base_cal, nominal)
            adaptive[nominal].append(np.maximum(base_query + correction, 0.0))
            standard[nominal].append(
                np.full(len(raw_query), conformal_quantile(residual[calibration], nominal), float)
            )
    return {
        "adaptive": {level: np.median(np.vstack(values), axis=0) for level, values in adaptive.items()},
        "standard": {level: np.median(np.vstack(values), axis=0) for level, values in standard.items()},
    }
