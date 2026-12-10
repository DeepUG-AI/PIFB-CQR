from __future__ import annotations

from typing import Any


PREDICTORS = (
    "CatBoost",
    "XGBoost",
    "LightGBM",
    "GradientBoosting",
    "GPR",
    "ExtraTrees",
    "RandomForest",
    "HistGradientBoosting",
    "SVR",
    "MLP",
    "AdaBoost",
)


SEARCH_SPACES: dict[str, dict[str, Any]] = {
    "CatBoost": {
        "iterations": [300, 1200, "int"],
        "depth": [4, 10, "int"],
        "learning_rate": [0.01, 0.12, "log_float"],
        "l2_leaf_reg": [0.01, 20.0, "log_float"],
        "random_strength": [0.0, 2.0, "float"],
        "subsample": [0.65, 1.0, "float"],
    },
    "XGBoost": {
        "n_estimators": [300, 1200, "int"],
        "max_depth": [3, 10, "int"],
        "learning_rate": [0.01, 0.12, "log_float"],
        "min_child_weight": [1.0, 12.0, "log_float"],
        "subsample": [0.65, 1.0, "float"],
        "colsample_bytree": [0.55, 1.0, "float"],
        "reg_alpha": [1e-5, 2.0, "log_float"],
        "reg_lambda": [0.05, 10.0, "log_float"],
    },
    "LightGBM": {
        "n_estimators": [300, 1200, "int"],
        "num_leaves": [15, 127, "int"],
        "max_depth": [3, 12, "int"],
        "learning_rate": [0.01, 0.12, "log_float"],
        "min_child_samples": [5, 40, "int"],
        "subsample": [0.65, 1.0, "float"],
        "colsample_bytree": [0.55, 1.0, "float"],
        "reg_alpha": [1e-5, 2.0, "log_float"],
        "reg_lambda": [0.05, 10.0, "log_float"],
    },
    "GradientBoosting": {
        "n_estimators": [250, 1100, "int"],
        "learning_rate": [0.01, 0.12, "log_float"],
        "max_depth": [2, 6, "int"],
        "min_samples_leaf": [2, 20, "int"],
        "subsample": [0.65, 1.0, "float"],
        "loss": ["squared_error", "huber", "categorical"],
    },
    "GPR": {
        "kernel": ["matern15", "matern25", "rbf", "categorical"],
        "length_scale": [0.2, 20.0, "log_float"],
        "noise_level": [1e-5, 2.0, "log_float"],
        "alpha": [1e-8, 1e-2, "log_float"],
    },
    "ExtraTrees": {
        "n_estimators": [300, 1200, "int"],
        "max_features": [0.4, 1.0, "float"],
        "min_samples_leaf": [1, 8, "int"],
        "max_depth": [8, 40, "int"],
    },
    "RandomForest": {
        "n_estimators": [300, 1200, "int"],
        "max_features": [0.4, 1.0, "float"],
        "min_samples_leaf": [1, 8, "int"],
        "max_depth": [8, 40, "int"],
    },
    "HistGradientBoosting": {
        "max_iter": [250, 1000, "int"],
        "learning_rate": [0.01, 0.12, "log_float"],
        "max_leaf_nodes": [15, 127, "int"],
        "min_samples_leaf": [5, 40, "int"],
        "l2_regularization": [1e-5, 10.0, "log_float"],
        "max_bins": [64, 255, "int"],
    },
    "SVR": {
        "C": [0.5, 2000.0, "log_float"],
        "epsilon": [0.005, 2.0, "log_float"],
        "gamma": [1e-5, 1.0, "log_float"],
    },
    "MLP": {
        "hidden": ["64", "128", "128_64", "256_128", "128_64_32", "categorical"],
        "activation": ["relu", "tanh", "categorical"],
        "alpha": [1e-6, 1e-1, "log_float"],
        "learning_rate_init": [1e-4, 1e-2, "log_float"],
        "batch_size": [16, 128, "int"],
    },
    "AdaBoost": {
        "n_estimators": [200, 1000, "int"],
        "learning_rate": [0.005, 0.3, "log_float"],
        "base_depth": [2, 8, "int"],
        "min_samples_leaf": [1, 12, "int"],
        "loss": ["linear", "square", "exponential", "categorical"],
    },
}



def make_predictor(name: str, params: dict[str, Any], seed: int):
    """Build a single-threaded estimator; all preprocessing stays inside folds."""
    if name == "CatBoost":
        from catboost import CatBoostRegressor

        return CatBoostRegressor(
            **params,
            loss_function="RMSE",
            bootstrap_type="Bernoulli",
            random_seed=seed,
            thread_count=1,
            verbose=False,
            allow_writing_files=False,
        )
    if name == "XGBoost":
        from xgboost import XGBRegressor

        return XGBRegressor(
            **params,
            objective="reg:squarederror",
            tree_method="hist",
            random_state=seed,
            n_jobs=1,
        )
    if name == "LightGBM":
        from lightgbm import LGBMRegressor

        return LGBMRegressor(
            **params,
            objective="regression",
            random_state=seed,
            n_jobs=1,
            verbosity=-1,
            deterministic=True,
            force_col_wise=True,
            subsample_freq=1,
        )
    if name == "GradientBoosting":
        from sklearn.ensemble import GradientBoostingRegressor

        return GradientBoostingRegressor(**params, random_state=seed)
    if name == "GPR":
        from sklearn.gaussian_process import GaussianProcessRegressor
        from sklearn.gaussian_process.kernels import ConstantKernel, Matern, RBF, WhiteKernel
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler

        kernel_name = params["kernel"]
        length_scale = float(params["length_scale"])
        base = (
            RBF(length_scale=length_scale, length_scale_bounds="fixed")
            if kernel_name == "rbf"
            else Matern(
                length_scale=length_scale,
                length_scale_bounds="fixed",
                nu=1.5 if kernel_name == "matern15" else 2.5,
            )
        )
        kernel = ConstantKernel(1.0, constant_value_bounds="fixed") * base + WhiteKernel(
            noise_level=float(params["noise_level"]), noise_level_bounds="fixed"
        )
        return Pipeline(
            [
                ("scale", StandardScaler()),
                (
                    "model",
                    GaussianProcessRegressor(
                        kernel=kernel,
                        alpha=float(params["alpha"]),
                        optimizer=None,
                        normalize_y=True,
                        random_state=seed,
                        copy_X_train=False,
                    ),
                ),
            ]
        )
    if name in ("ExtraTrees", "RandomForest"):
        from sklearn.ensemble import ExtraTreesRegressor, RandomForestRegressor

        constructor = ExtraTreesRegressor if name == "ExtraTrees" else RandomForestRegressor
        return constructor(**params, random_state=seed, n_jobs=1)
    if name == "HistGradientBoosting":
        from sklearn.ensemble import HistGradientBoostingRegressor

        return HistGradientBoostingRegressor(**params, random_state=seed)
    if name == "SVR":
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler
        from sklearn.svm import SVR

        return Pipeline(
            [("scale", StandardScaler()), ("model", SVR(kernel="rbf", **params))]
        )
    if name == "MLP":
        from sklearn.neural_network import MLPRegressor
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import StandardScaler

        mapping = {
            "64": (64,),
            "128": (128,),
            "128_64": (128, 64),
            "256_128": (256, 128),
            "128_64_32": (128, 64, 32),
        }
        values = dict(params)
        values["hidden_layer_sizes"] = mapping.pop(values.pop("hidden"))
        values["batch_size"] = int(values["batch_size"])
        return Pipeline(
            [
                ("scale", StandardScaler()),
                (
                    "model",
                    MLPRegressor(
                        **values,
                        solver="adam",
                        max_iter=2500,
                        early_stopping=True,
                        validation_fraction=0.15,
                        n_iter_no_change=80,
                        random_state=seed,
                    ),
                ),
            ]
        )
    if name == "AdaBoost":
        from sklearn.ensemble import AdaBoostRegressor
        from sklearn.tree import DecisionTreeRegressor

        values = dict(params)
        base_depth = int(values.pop("base_depth"))
        leaf = int(values.pop("min_samples_leaf"))
        base = DecisionTreeRegressor(
            max_depth=base_depth, min_samples_leaf=leaf, random_state=seed
        )
        return AdaBoostRegressor(estimator=base, **values, random_state=seed)
    raise KeyError(name)
