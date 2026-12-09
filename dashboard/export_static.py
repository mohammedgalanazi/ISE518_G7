"""Export the dashboard as static data for the GitHub Pages version (docs/index.html).

GitHub Pages serves static files only, so it cannot run Streamlit or TensorFlow. This script runs the
trained models once and writes every per-cycle prediction of the 100 FD001 test engines to
docs/dashboard_data.js; the page in docs/ then recomputes all tables and charts in the browser.

Usage, from the repository root (after the models are trained):
    python dashboard/pipeline.py          # only if dashboard/artifacts/ does not exist yet
    python dashboard/export_static.py
"""
import json
import time
from pathlib import Path

import numpy as np

import pipeline as P

OUT = Path(__file__).resolve().parent.parent / "docs" / "dashboard_data.js"


def main():
    # Load the saved models and predict every cycle of every test engine (same code path as the app).
    predictor = P.Predictor()
    train_raw, test_raw, test_rul = P.load_raw()
    _, _, te_df, _ = P.prepare(train_raw, test_raw)
    cycle_pred = predictor.predict_fleet(te_df)

    engines = []
    for i, (unit, g) in enumerate(cycle_pred.groupby("unit", sort=True)):
        raw = test_raw[test_raw["unit_number"] == unit].sort_values("time_cycles")
        engines.append({
            "unit": int(unit),
            "n": int(len(g)),                                  # cycles observed (cycle numbers are 1..n)
            "rul_end": float(test_rul[i]),                     # true RUL at the last observed cycle
            "pred": {m: [round(float(v), 1) for v in g[m]] for m in P.MODELS},
            "sensors": {s: [round(float(v), 3) for v in raw[s]] for s in P.FEATURES},
        })

    payload = {
        "models": P.MODELS,
        "r_max": P.R_MAX,
        "tau": P.TAU,
        "lstm_window": predictor.L,
        "margins": {k: round(v, 2) for k, v in predictor.meta["margins"].items()},
        "train_time_s": {k: round(v, 2) for k, v in predictor.meta["train_time_s"].items()},
        "config": predictor.meta["final_config"],
        "tf_version": predictor.meta["tf_version"],
        "exported_at": time.strftime("%Y-%m-%d"),
        "sensor_names": {s: list(P.SENSOR_NAMES[s]) for s in P.FEATURES},
        "engines": engines,
    }
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text("window.DASHBOARD_DATA = " + json.dumps(payload, separators=(",", ":")) + ";\n")
    last = cycle_pred.groupby("unit").tail(1)
    for m in P.MODELS:  # printed so the export can be checked against the notebook
        print(m, {k: round(v, 2) for k, v in P.regression_metrics(test_rul, last[m]).items()})
    print(f"Wrote {OUT} ({OUT.stat().st_size / 1e6:.2f} MB, {len(engines)} engines)")


if __name__ == "__main__":
    main()
