"""Recompute historical interval bounds and check archived point predictions."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

from intervals import deploy_radii, interval_score


def main():
    root = Path(__file__).resolve().parent
    records = pd.read_excel(root / "UHPC_data.xlsx")
    centers = pd.read_csv(root / "canonical_centers.csv", float_precision="round_trip")
    intervals = pd.read_csv(root / "historical_intervals.csv", float_precision="round_trip")
    assessment = pd.read_csv(root / "assessment_predictions.csv", float_precision="round_trip")
    settings = json.loads((root / "settings.json").read_text())
    train = centers[centers.stage == "training_oof"].sort_values("sample_id")
    test = centers[centers.stage == "known408"].sort_values("sample_id")
    x = records.iloc[:, 2:26].to_numpy(float)
    y = records.iloc[:, 26].to_numpy(float)
    np.testing.assert_allclose(train.y_true, y[:952])
    np.testing.assert_allclose(test.y_true, y[952:1360])
    radii = deploy_radii(x[:952], y[:952], train.y_pred.to_numpy(), x[952:1360],
                         test.y_pred.to_numpy(), train.fold.to_numpy(),
                         settings["interval_spec"], settings["interval_seed"])
    for stage, group in intervals.groupby("stage"):
        ids = np.sort(group.sample_id.unique())
        rmse = np.sqrt(np.mean((test.y_pred.to_numpy()[ids] - test.y_true.to_numpy()[ids])**2))
        print(f"{stage} canonical RMSE: {rmse:.4f} MPa")
        for (method, level), samples in group.groupby(["method", "nominal"]):
            s = samples.sort_values("sample_id")
            r = radii[method][level][ids]
            lower, upper = test.y_pred.to_numpy()[ids] - r, test.y_pred.to_numpy()[ids] + r
            np.testing.assert_allclose(lower, s.lower, rtol=0, atol=1e-6)
            np.testing.assert_allclose(upper, s.upper, rtol=0, atol=1e-6)
            covered = (lower <= s.y_true) & (s.y_true <= upper)
            score = interval_score(s.y_true, lower, upper, level)
            print(f"  {method} {level:.0%}: coverage={covered.mean():.3%}, "
                  f"width={np.mean(2*r):.3f}, interval score={np.mean(score):.3f}")
    np.testing.assert_array_equal(records.loc[1360:, "Record ID"].to_numpy(dtype=int), assessment.sample_id)
    np.testing.assert_allclose(y[1360:], assessment.observed_strength)
    error = assessment["PIFB-CQR"] - y[1360:]
    rmse = np.sqrt(np.mean(error**2))
    mae = np.abs(error).mean()
    summary = pd.read_csv(root / "assessment_metrics.csv").set_index("model")
    np.testing.assert_allclose([rmse, mae], summary.loc["PIFB-CQR", ["RMSE_MPa", "MAE_MPa"]], rtol=0, atol=0.00005)
    print(f"394 records, PIFB-CQR: RMSE={rmse:.4f}, MAE={mae:.4f} MPa")


if __name__ == "__main__":
    main()
