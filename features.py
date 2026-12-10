import numpy as np


def safe_ratio(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    return np.asarray(left, float) / np.maximum(np.abs(np.asarray(right, float)), 1e-8)


def physics_view(raw: np.ndarray) -> np.ndarray:
    x = np.asarray(raw, float)
    if x.shape[1] != 24:
        raise ValueError(f"Expected 24 inputs, found {x.shape}")
    cement, grade = x[:, 0], x[:, 1]
    silica, flyash, limestone, quartz, glass, meta, ggbfs, slag = [x[:, i] for i in range(2, 10)]
    sand, sand_size, fiber, length, diameter = [x[:, i] for i in range(13, 18)]
    water, reducer, temperature, specimen_size, aspect, specimen_type = [x[:, i] for i in range(18, 24)]
    binder_defined = cement + silica + flyash + glass + meta + ggbfs + slag
    powders_all = binder_defined + limestone + quartz
    supplementary = silica + flyash + limestone + quartz + glass + meta + ggbfs + slag
    positive = np.maximum(x[:, :21], 0.0)
    derived = np.column_stack(
        (
            safe_ratio(water, binder_defined), safe_ratio(reducer, binder_defined),
            safe_ratio(reducer, water), safe_ratio(supplementary, powders_all),
            safe_ratio(cement, powders_all), safe_ratio(flyash + ggbfs + slag, powders_all),
            safe_ratio(silica + meta, powders_all), safe_ratio(sand, powders_all),
            safe_ratio(fiber, powders_all), safe_ratio(length, diameter),
            safe_ratio(specimen_size, np.maximum(aspect, 1e-8)), grade * safe_ratio(cement, powders_all),
            temperature / 100.0, specimen_type, np.log1p(positive),
            np.log1p(np.maximum(binder_defined, 0.0)), np.log1p(np.maximum(powders_all, 0.0)),
        )
    )
    design = np.column_stack((x, derived))
    if not np.isfinite(design).all():
        raise RuntimeError("Non-finite value in physics view")
    return design

def shrink_labels(x: np.ndarray, y: np.ndarray, alpha: float) -> np.ndarray:
    _, groups = np.unique(np.ascontiguousarray(x), axis=0, return_inverse=True)
    result = y.copy()
    for group in np.unique(groups):
        ids = np.flatnonzero(groups == group)
        if len(ids) > 1:
            center = float(np.mean(result[ids]))
            result[ids] = (1.0 - alpha) * result[ids] + alpha * center
    return result


def compact_disagreement_features(predictions: np.ndarray) -> np.ndarray:
    center = np.mean(predictions, axis=1)
    deviation = predictions - center[:, None]
    return np.column_stack(
        (
            predictions,
            np.mean(np.abs(deviation), axis=1),
            np.std(predictions, axis=1),
            np.ptp(predictions, axis=1),
            np.median(predictions, axis=1),
        )
    )
