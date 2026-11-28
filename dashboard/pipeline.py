"""Data pipeline and models for the ISE 518 Group 7 RUL dashboard.

This module reproduces the notebook pipeline (notebook/ISE518_G7_RUL_Prediction.ipynb) exactly:
same URLs, sensors, capped target, engine split, scaling, windows, features, models and seeds.
It trains the three models once and stores them in dashboard/artifacts/ so the app starts quickly.
"""
import io
import json
import os
import random
import time
import urllib.request
import zipfile
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.preprocessing import MinMaxScaler

# TensorFlow settings must be applied before the import (same as the notebook)
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
os.environ.setdefault("TF_ENABLE_ONEDNN_OPTS", "0")
os.environ.setdefault("CUDA_VISIBLE_DEVICES", "-1")
import tensorflow as tf  # noqa: E402

tf.get_logger().setLevel("ERROR")

# ---------------------------------------------------------------
# Constants (identical to the notebook)
# ---------------------------------------------------------------
SEED = 42
R_MAX = 125
WINDOW = 30                      # window of the Random Forest and Linear Regression features
VAL_FRACTION = 0.2
TAU = 20                         # planning lead time (cycles)
ZONE = TAU + 30                  # decision zone used to estimate the safety margin
FINAL_CONFIG = {"layers": 1, "units": 64, "dropout": 0.2, "lr": 1e-3, "window": 40}   # selected in Section 3.4
MAX_EPOCHS, PATIENCE, BATCH_SIZE = 100, 10, 128                                      # FAST_MODE settings

COURSE_CSV_URL = "https://raw.githubusercontent.com/Dr-AlaaKhamis/ISE518/main/datasets/nasa_rul.csv"
NASA_ZIP_URL = "https://data.nasa.gov/docs/legacy/CMAPSSData.zip"

SETTING_COLS = ["setting_1", "setting_2", "setting_3"]
SENSOR_COLS = [f"s_{i}" for i in range(1, 22)]
RAW_COLS = ["unit_number", "time_cycles"] + SETTING_COLS + SENSOR_COLS
FEATURES = ["s_2", "s_3", "s_4", "s_7", "s_8", "s_9", "s_11", "s_12",
            "s_13", "s_14", "s_15", "s_17", "s_20", "s_21"]
MODELS = ["LSTM", "Random Forest", "Linear Regression"]

# Sensor symbols and units from Table 2 of Saxena et al. (2008)
SENSOR_NAMES = {"s_2": ("T24", "Total temperature at LPC outlet", "degR"),
                "s_3": ("T30", "Total temperature at HPC outlet", "degR"),
                "s_4": ("T50", "Total temperature at LPT outlet", "degR"),
                "s_7": ("P30", "Total pressure at HPC outlet", "psia"),
                "s_8": ("Nf", "Physical fan speed", "rpm"),
                "s_9": ("Nc", "Physical core speed", "rpm"),
                "s_11": ("Ps30", "Static pressure at HPC outlet", "psia"),
                "s_12": ("phi", "Ratio of fuel flow to Ps30", "pps/psi"),
                "s_13": ("NRf", "Corrected fan speed", "rpm"),
                "s_14": ("NRc", "Corrected core speed", "rpm"),
                "s_15": ("BPR", "Bypass ratio", "-"),
                "s_17": ("htBleed", "Bleed enthalpy", "-"),
                "s_20": ("W31", "HPT coolant bleed", "lbm/s"),
                "s_21": ("W32", "LPT coolant bleed", "lbm/s")}

HERE = Path(__file__).resolve().parent
CACHE_DIR = HERE / "cache"          # downloaded raw files (gitignored)
ART_DIR = HERE / "artifacts"        # trained models and precomputed tables (gitignored)


# ---------------------------------------------------------------
# Data loading
# ---------------------------------------------------------------
def download_bytes(url, retries=3, timeout=300):
    # GET a URL into memory, retrying on errors and treating an empty body as a failure.
    request = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (ISE518 dashboard)"})
    for attempt in range(1, retries + 1):
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                payload = response.read()
            if not payload:
                raise IOError("empty response")
            return payload
        except Exception as exc:  # network error, timeout or empty body
            if attempt == retries:
                raise RuntimeError(f"Could not download {url}: {exc}") from exc
            time.sleep(5 * attempt)


def cached_download(url, name):
    # Download once from the public URL and keep a local copy so later starts are instant.
    CACHE_DIR.mkdir(exist_ok=True)
    path = CACHE_DIR / name
    if not path.exists():
        path.write_bytes(download_bytes(url))
    return path.read_bytes()


def load_raw():
    # Course CSV (training set with RUL) and the official NASA FD001 test set with its true RUL.
    train_raw = pd.read_csv(io.BytesIO(cached_download(COURSE_CSV_URL, "nasa_rul.csv")))
    archive = zipfile.ZipFile(io.BytesIO(cached_download(NASA_ZIP_URL, "CMAPSSData.zip")))

    def table(member):
        with archive.open(member) as handle:
            return pd.read_csv(handle, sep=r"\s+", header=None).dropna(axis=1, how="all")

    test_raw = table("test_FD001.txt")
    test_raw.columns = RAW_COLS
    test_rul = table("RUL_FD001.txt").iloc[:, 0].to_numpy(dtype=float)
    return train_raw, test_raw, test_rul


# ---------------------------------------------------------------
# Preparation (Section 2.4 to 2.6 of the notebook)
# ---------------------------------------------------------------
def prepare(train_raw, test_raw):
    # Capped target, engine split, scaling fit on training engines only.
    train_df = train_raw[["unit_number", "time_cycles"] + FEATURES + ["RUL"]].copy()
    train_df["y"] = np.minimum(train_df["RUL"], R_MAX)
    rng = np.random.default_rng(SEED)
    all_units = np.sort(train_df["unit_number"].unique())
    val_units = np.sort(rng.choice(all_units, size=int(round(VAL_FRACTION * len(all_units))), replace=False))
    train_units = np.setdiff1d(all_units, val_units)
    tr_df = train_df[train_df["unit_number"].isin(train_units)].copy()
    va_df = train_df[train_df["unit_number"].isin(val_units)].copy()
    te_df = test_raw[["unit_number", "time_cycles"] + FEATURES].copy()
    scaler = MinMaxScaler().fit(tr_df[FEATURES])
    for frame in (tr_df, va_df, te_df):
        frame[FEATURES] = scaler.transform(frame[FEATURES])
    return tr_df, va_df, te_df, scaler


def make_windows(df, window, target="y"):
    # All sliding windows (stride 1) within each engine and the target at each window end.
    X_parts, y_parts, unit_parts = [], [], []
    for unit, g in df.groupby("unit_number", sort=True):
        values = g[FEATURES].to_numpy(dtype=np.float32)
        if len(values) < window:
            continue
        X_parts.append(np.lib.stride_tricks.sliding_window_view(values, (window, len(FEATURES)))[:, 0])
        y_parts.append(g[target].to_numpy(dtype=np.float32)[window - 1:])
        unit_parts.append(np.full(len(values) - window + 1, unit))
    return np.concatenate(X_parts), np.concatenate(y_parts), np.concatenate(unit_parts)


def windows_every_cycle(values, L):
    # One window per cycle of one engine (scaled array of shape (T, p)); early cycles are edge-padded.
    values = np.asarray(values, dtype=np.float32)
    padded = np.vstack([np.repeat(values[:1], L - 1, axis=0), values])
    return np.lib.stride_tricks.sliding_window_view(padded, (L, values.shape[1]))[:, 0]


def window_features(X):
    # Last value, mean, standard deviation and least-squares slope of each sensor (float64, as in the notebook).
    X = np.asarray(X, dtype=np.float64)
    n, L, p = X.shape
    t = np.arange(L, dtype=np.float64) - (L - 1) / 2.0
    mean = X.mean(axis=1)
    slope = ((X - mean[:, None, :]) * t[None, :, None]).sum(axis=1) / np.sum(t ** 2)
    blocks = {"last": X[:, -1, :], "mean": mean, "std": X.std(axis=1), "slope": slope}
    return pd.DataFrame({f"{s}_{stat}": blocks[stat][:, j] for stat in blocks for j, s in enumerate(FEATURES)})


def clip_rul(pred):
    # Keep predictions inside the range of the capped target.
    return np.clip(np.asarray(pred, dtype=float).ravel(), 0.0, R_MAX)


# ---------------------------------------------------------------
# Metrics (Section 3.2)
# ---------------------------------------------------------------
def phm08_score(y_true, y_pred):
    # Asymmetric PHM08 score: d = predicted - true; late predictions (d >= 0) cost more.
    d = np.asarray(y_pred, dtype=float) - np.asarray(y_true, dtype=float)
    return float(np.sum(np.where(d < 0, np.exp(-d / 13.0) - 1.0, np.exp(d / 10.0) - 1.0)))


def regression_metrics(y_true, y_pred):
    # MAE, RMSE, R^2, PHM08 and share of late predictions.
    y_true, y_pred = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    err = y_pred - y_true
    return {"MAE": float(np.mean(np.abs(err))), "RMSE": float(np.sqrt(np.mean(err ** 2))),
            "R2": float(1 - np.sum(err ** 2) / np.sum((y_true - y_true.mean()) ** 2)),
            "PHM08": phm08_score(y_true, y_pred), "late share": float(np.mean(err > 0))}


# ---------------------------------------------------------------
# Models
# ---------------------------------------------------------------
def build_lstm(window, layers=1, units=64, dropout=0.2, lr=1e-3):
    # Same architecture as the notebook: LSTM layer(s) with dropout and one linear output.
    model = tf.keras.Sequential()
    model.add(tf.keras.layers.Input(shape=(window, len(FEATURES))))
    for i in range(layers):
        model.add(tf.keras.layers.LSTM(units, return_sequences=i < layers - 1))
        model.add(tf.keras.layers.Dropout(dropout))
    model.add(tf.keras.layers.Dense(1))
    model.compile(optimizer=tf.keras.optimizers.Adam(learning_rate=lr), loss="mse")
    return model


def train_all(progress=print):
    # Train the selected LSTM, the Random Forest and Linear Regression, then save everything to ART_DIR.
    random.seed(SEED)
    np.random.seed(SEED)
    tf.keras.utils.set_random_seed(SEED)
    tf.config.experimental.enable_op_determinism()

    progress("Loading data from the public URLs")
    train_raw, test_raw, test_rul = load_raw()
    tr_df, va_df, te_df, scaler = prepare(train_raw, test_raw)
    L = FINAL_CONFIG["window"]

    progress("Training the LSTM (about a minute on CPU)")
    Xtr, ytr, _ = make_windows(tr_df, L)
    Xva, yva, _ = make_windows(va_df, L)
    tf.keras.utils.set_random_seed(SEED)
    lstm = build_lstm(L, FINAL_CONFIG["layers"], FINAL_CONFIG["units"], FINAL_CONFIG["dropout"], FINAL_CONFIG["lr"])
    stopper = tf.keras.callbacks.EarlyStopping(monitor="val_loss", patience=PATIENCE, restore_best_weights=True)
    start = time.perf_counter()
    lstm.fit(Xtr, ytr / R_MAX, validation_data=(Xva, yva / R_MAX), epochs=MAX_EPOCHS,
             batch_size=BATCH_SIZE, callbacks=[stopper], shuffle=True, verbose=0)
    train_time = {"LSTM": time.perf_counter() - start}

    progress("Training Random Forest and Linear Regression")
    X30, y30, _ = make_windows(tr_df, WINDOW)
    Xva30, yva30, _ = make_windows(va_df, WINDOW)
    F_train, F_val = window_features(X30), window_features(Xva30)
    start = time.perf_counter()
    rf = RandomForestRegressor(n_estimators=300, min_samples_leaf=5, max_features=0.5,
                               n_jobs=-1, random_state=SEED).fit(F_train, y30)
    train_time["Random Forest"] = time.perf_counter() - start
    start = time.perf_counter()
    lr = LinearRegression().fit(F_train, y30)
    train_time["Linear Regression"] = time.perf_counter() - start

    progress("Computing safety margins and test predictions")
    # Safety margin: 95th percentile of (prediction - truth) on validation windows with true RUL <= ZONE
    val_pred = {"LSTM": (clip_rul(lstm.predict(Xva, batch_size=2048, verbose=0) * R_MAX), yva),
                "Random Forest": (clip_rul(rf.predict(F_val)), yva30),
                "Linear Regression": (clip_rul(lr.predict(F_val)), yva30)}
    margins = {}
    for name, (p, y) in val_pred.items():
        zone = y <= ZONE
        margins[name] = float(max(0.0, np.percentile(p[zone] - y[zone], 95)))

    ART_DIR.mkdir(exist_ok=True)
    lstm.save(ART_DIR / "lstm.keras")
    joblib.dump({"rf": rf, "lr": lr, "scaler": scaler}, ART_DIR / "sklearn_models.joblib")
    meta = {"margins": margins, "train_time_s": train_time, "final_config": FINAL_CONFIG,
            "trained_at": time.strftime("%Y-%m-%d %H:%M"), "tf_version": tf.__version__}
    (ART_DIR / "meta.json").write_text(json.dumps(meta, indent=2))
    progress("Done")


def artifacts_ready():
    # True when all trained models are on disk.
    return all((ART_DIR / f).exists() for f in ["lstm.keras", "sklearn_models.joblib", "meta.json"])


class Predictor:
    """Loads the trained models and predicts RUL at every cycle of any engine history."""

    def __init__(self):
        self.lstm = tf.keras.models.load_model(ART_DIR / "lstm.keras")
        bundle = joblib.load(ART_DIR / "sklearn_models.joblib")
        self.rf, self.lr, self.scaler = bundle["rf"], bundle["lr"], bundle["scaler"]
        self.meta = json.loads((ART_DIR / "meta.json").read_text())
        self.L = self.meta["final_config"]["window"]

    def scale(self, raw_frame):
        # Apply the training-engine min-max scaler to raw sensor readings.
        return self.scaler.transform(raw_frame[FEATURES]).astype(np.float32)

    def predict_history(self, scaled):
        # Predicted RUL of every model at every cycle of one engine (scaled array of shape (T, 14)).
        X_l = windows_every_cycle(scaled, self.L)
        F_30 = window_features(windows_every_cycle(scaled, WINDOW))
        return pd.DataFrame({"LSTM": clip_rul(self.lstm.predict(X_l, batch_size=2048, verbose=0) * R_MAX),
                             "Random Forest": clip_rul(self.rf.predict(F_30)),
                             "Linear Regression": clip_rul(self.lr.predict(F_30))})

    def predict_fleet(self, te_scaled_df):
        # Predictions at every cycle of every engine in a scaled test frame (one batched call per model).
        X_l, X_30, meta = [], [], []
        for unit, g in te_scaled_df.groupby("unit_number", sort=True):
            values = g[FEATURES].to_numpy(dtype=np.float32)
            X_l.append(windows_every_cycle(values, self.L))
            X_30.append(windows_every_cycle(values, WINDOW))
            meta.append(pd.DataFrame({"unit": unit, "cycle": g["time_cycles"].to_numpy()}))
        out = pd.concat(meta, ignore_index=True)
        F_30 = window_features(np.concatenate(X_30))
        out["LSTM"] = clip_rul(self.lstm.predict(np.concatenate(X_l), batch_size=4096, verbose=0) * R_MAX)
        out["Random Forest"] = clip_rul(self.rf.predict(F_30))
        out["Linear Regression"] = clip_rul(self.lr.predict(F_30))
        return out


def simulate_policy(cycle_pred, pred_col, threshold, tau=TAU, smooth=False, first_cycle=31):
    # Notebook Section 5.1 rule: remove at the first cycle with prediction <= threshold; classify each engine.
    df = cycle_pred[cycle_pred["cycle"] >= first_cycle][["unit", "cycle", "true_rul", pred_col]]
    df = df.rename(columns={pred_col: "pred"})
    if smooth:
        df["pred"] = df.groupby("unit")["pred"].transform(lambda s: s.rolling(3, min_periods=1).median())
    rows = []
    for unit, g in df.groupby("unit", sort=True):
        alarm = g[g["pred"] <= threshold]
        if len(alarm):
            r = float(alarm["true_rul"].iloc[0])
            outcome = "timely" if r >= tau else "late"
            rows.append({"unit": unit, "outcome": outcome, "alarm cycle": int(alarm["cycle"].iloc[0]),
                         "true RUL at alarm": r, "cycles given up": r - tau if outcome == "timely" else 0.0})
        else:
            r_end = float(g["true_rul"].iloc[-1])
            rows.append({"unit": unit, "outcome": "missed" if r_end < tau else "not yet due",
                         "alarm cycle": np.nan, "true RUL at alarm": np.nan, "cycles given up": 0.0})
    return pd.DataFrame(rows)


if __name__ == "__main__":
    train_all()
