"""PIFB point-model architecture. Fitted deployment assets are supplied separately."""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import time
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from base_models import PREDICTORS, make_predictor
from features import physics_view, shrink_labels, compact_disagreement_features

class PIFBDeployment:
    def __init__(
        self,
        raw: np.ndarray,
        target: np.ndarray,
        seed: int,
        sage_weights: np.ndarray,
        sage_intercept: float,
        selected_parameters: dict[str, Any],
        protocol: dict[str, Any],
    ) -> None:
        self.raw = np.asarray(raw, float)
        self.target = np.asarray(target, float)
        self.seed = int(seed)
        self.sage_weights = np.asarray(sage_weights, float)
        self.sage_intercept = float(sage_intercept)
        self.parameters = selected_parameters
        self.protocol = protocol
        self.base_models: list[Any] = []
        self.tabpfn: TabPFNRegressor | None = None
        self.tabicl: TabICLRegressor | None = None
        self.fit_seconds = 0.0

    def fit(self) -> "PIFBDeployment":
        from tabicl import TabICLRegressor
        from tabpfn import TabPFNRegressor
        from tabpfn.constants import ModelVersion

        started = time.perf_counter()
        self.base_models = []
        for name in PREDICTORS:
            model = make_predictor(name, self.parameters[name]["parameters"], self.seed)
            with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                model.fit(self.raw, self.target)
            self.base_models.append(model)
        candidate = self.protocol["candidate"]
        self.tabpfn = TabPFNRegressor.create_default_for_version(
            ModelVersion.V3,
            model_path=Path(candidate["tabpfn_checkpoint"]),
            n_estimators=int(candidate["tabpfn_estimators"]),
            auto_scale_n_estimators=False,
            device="cpu",
            random_state=self.seed,
            n_preprocessing_jobs=1,
            ignore_pretraining_limits=True,
            show_progress_bar=False,
        )
        self.tabpfn.fit(physics_view(self.raw), shrink_labels(self.raw, self.target, float(candidate["replicate_shrinkage"])))
        self.tabicl = TabICLRegressor(
            n_estimators=int(candidate["tabicl_estimators"]),
            model_path=Path(candidate["tabicl_checkpoint"]),
            allow_auto_download=False,
            device="cpu",
            use_amp=False,
            use_fa3=False,
            offload_mode=False,
            random_state=self.seed,
            n_jobs=1,
            verbose=False,
        )
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            self.tabicl.fit(self.raw, self.target)
        self.fit_seconds = time.perf_counter() - started
        return self

    def predict_components(self, query: np.ndarray) -> np.ndarray:
        query = np.asarray(query, float)
        base = np.column_stack([np.asarray(model.predict(query), float) for model in self.base_models])
        sage = compact_disagreement_features(base) @ self.sage_weights + self.sage_intercept
        if self.tabpfn is None or self.tabicl is None:
            raise RuntimeError("Deployment is not fitted")
        output = self.tabpfn.predict(physics_view(query), output_type="full")
        tabpfn = 0.5 * output["mean"] + 0.5 * output["median"]
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            tabicl = np.asarray(self.tabicl.predict(query), float)
        return np.column_stack((sage, tabpfn, tabicl))

    def predict(self, query: np.ndarray) -> np.ndarray:
        weights = np.asarray(self.protocol["candidate"]["weights"]["Full_SAGE_TabPFN_TabICL"], float)
        return self.predict_components(query) @ weights


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="CSV with X01 through X24 in model units")
    parser.add_argument("checkpoints", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--deployment-settings", type=Path,
                        help="Separately supplied fitted point-model configuration (JSON)")
    args = parser.parse_args()
    if args.deployment_settings is None:
        parser.error("New-mixture inference requires a separate deployment configuration and foundation checkpoints. See README.md for pre-acceptance release scope.")
    if not args.deployment_settings.is_file():
        parser.error(f"Deployment configuration not found: {args.deployment_settings}")
    config = json.loads(args.deployment_settings.read_text())
    required = {"seed", "parameters", "candidate", "sage_weights", "sage_intercept"}
    if not required.issubset(config) or "Full_SAGE_TabPFN_TabICL" not in config.get("candidate", {}).get("weights", {}):
        parser.error("Expected a complete fitted point-model configuration. Public settings.json contains interval settings only.")
    root = Path(__file__).resolve().parent
    training = pd.read_excel(root / "UHPC_data.xlsx").iloc[:952]
    for key in ("tabpfn_checkpoint", "tabicl_checkpoint"):
        path = args.checkpoints / config["candidate"][key]
        if not path.is_file():
            parser.error(f"Required checkpoint missing: {path}")
        config["candidate"][key] = str(path)
    model = PIFBDeployment(training.iloc[:, 2:26], training.iloc[:, 26],
                           config["seed"], config["sage_weights"], config["sage_intercept"],
                           config["parameters"], config).fit()
    query = pd.read_csv(args.query)
    components = model.predict_components(query[[f"X{i:02}" for i in range(1, 25)]])
    out = pd.DataFrame(components, columns=["SAGE-PB", "TabPFN-Physics", "TabICL-Raw"])
    out["PIFB-CQR"] = components @ config["candidate"]["weights"]["Full_SAGE_TabPFN_TabICL"]
    if "sample_id" in query:
        out.insert(0, "sample_id", query["sample_id"])
    out.to_csv(args.output, index=False)
