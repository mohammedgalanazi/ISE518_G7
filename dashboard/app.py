"""ISE 518 Group 7: interactive RUL and maintenance dashboard (Streamlit).

Run from the project root:
    streamlit run dashboard/app.py
The first start downloads the data from the public URLs and trains the three models (about a minute);
later starts load the saved models from dashboard/artifacts/.
"""
import io
import json
import time

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import pipeline as P

st.set_page_config(page_title="ISE 518 G7 Engine RUL Dashboard", page_icon="✈", layout="wide")
COLORS = {"LSTM": "#4C72B0", "Random Forest": "#55A868", "Linear Regression": "#8172B2"}
OUTCOME_COLORS = {"timely": "#55A868", "late": "#DD8452", "missed": "#C44E52", "not yet due": "#8C8C8C"}


# ---------------------------------------------------------------
# Cached resources: data, models and fleet predictions
# ---------------------------------------------------------------
@st.cache_resource(show_spinner=False)
def get_predictor():
    # Train once if no saved models exist, then load them.
    if not P.artifacts_ready():
        with st.status("First start: downloading data and training the models...", expanded=True) as status:
            P.train_all(progress=st.write)
            status.update(label="Models trained and saved", state="complete")
    return P.Predictor()


@st.cache_data(show_spinner="Loading FD001 data...")
def get_data():
    # Raw and scaled frames (scaler fit on training engines only, as in the notebook).
    train_raw, test_raw, test_rul = P.load_raw()
    tr_df, va_df, te_df, _ = P.prepare(train_raw, test_raw)
    return train_raw, test_raw, test_rul, va_df, te_df


@st.cache_data(show_spinner="Predicting every cycle of every test engine...")
def get_fleet_predictions(_predictor, _te_df, test_rul):
    # Predictions of the three models at every cycle, plus the true RUL at each cycle.
    cp = _predictor.predict_fleet(_te_df)
    last_cycle = _te_df.groupby("unit_number")["time_cycles"].max()
    rul_end = pd.Series(test_rul, index=np.sort(_te_df["unit_number"].unique()))
    cp["true_rul"] = rul_end.loc[cp["unit"]].to_numpy() + last_cycle.loc[cp["unit"]].to_numpy() - cp["cycle"].to_numpy()
    return cp


predictor = get_predictor()
train_raw, test_raw, test_rul, va_df, te_df = get_data()
cycle_pred = get_fleet_predictions(predictor, te_df, test_rul)
last = cycle_pred.groupby("unit").tail(1).reset_index(drop=True)          # prediction at the last observed cycle
margins = predictor.meta["margins"]

# ---------------------------------------------------------------
# Sidebar: decision settings shared by all tabs
# ---------------------------------------------------------------
st.sidebar.title("✈ Engine RUL Dashboard")
st.sidebar.caption("ISE 518, KFUPM, Fall 2026, Group 7. NASA C-MAPSS FD001.")
model_choice = st.sidebar.selectbox("Model for decisions", P.MODELS, index=0)
tau = st.sidebar.slider("Planning lead time τ (cycles)", 5, 50, P.TAU)
use_val_margin = st.sidebar.checkbox("Use safety margin from validation errors", value=True)
margin = margins[model_choice] if use_val_margin else st.sidebar.slider("Safety margin m (cycles)", 0.0, 50.0, 10.0, 0.5)
smooth = st.sidebar.checkbox("3-cycle moving median", value=True)
threshold = tau + margin
st.sidebar.metric("Alarm threshold τ + m", f"{threshold:.1f} cycles", help="Remove when predicted RUL ≤ τ + m")
st.sidebar.caption(f"Validation margins: " + ", ".join(f"{k} {v:.1f}" for k, v in margins.items()))

tabs = st.tabs(["Fleet overview", "Engine explorer", "Maintenance policy", "Live monitor", "Model comparison",
                "Score your own data", "About"])


# ---------------------------------------------------------------
# 1. Fleet overview: current status of the 100 test engines
# ---------------------------------------------------------------
with tabs[0]:
    st.subheader("Fleet status at the last observed cycle")
    status = last[["unit", "cycle", model_choice, "true_rul"]].rename(
        columns={"cycle": "cycles flown", model_choice: "predicted RUL", "true_rul": "true RUL"})
    status["status"] = np.select([status["predicted RUL"] <= threshold, status["predicted RUL"] <= threshold + 30],
                                 ["REMOVE", "WATCH"], "OK")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Engines monitored", len(status))
    c2.metric("Remove now", int((status["status"] == "REMOVE").sum()))
    c3.metric("Watch list", int((status["status"] == "WATCH").sum()), help=f"within 30 cycles of the threshold")
    c4.metric(f"{model_choice} test RMSE", f"{P.regression_metrics(test_rul, last[model_choice])['RMSE']:.2f} cycles")

    left, right = st.columns([3, 2])
    with left:
        fig = px.bar(status.sort_values("predicted RUL"), x="unit", y="predicted RUL", color="status",
                     color_discrete_map={"REMOVE": "#C44E52", "WATCH": "#DD8452", "OK": "#55A868"},
                     category_orders={"status": ["REMOVE", "WATCH", "OK"]},
                     hover_data=["cycles flown", "true RUL"], title=f"Predicted RUL per engine ({model_choice})")
        fig.add_hline(y=threshold, line_dash="dash", line_color="#C44E52", annotation_text="τ + m")
        fig.update_xaxes(type="category", categoryorder="total ascending", showticklabels=False)
        st.plotly_chart(fig, width="stretch")
    with right:
        st.markdown("**Engines to act on** (lowest predicted RUL first)")
        st.dataframe(status.sort_values("predicted RUL").head(15).round(1), hide_index=True, width="stretch")
    st.caption("True RUL is shown because this is the NASA benchmark test set; in service it would be unknown.")


# ---------------------------------------------------------------
# 2. Engine explorer: sensors and RUL trajectory of one engine
# ---------------------------------------------------------------
with tabs[1]:
    unit = st.selectbox("Test engine", sorted(te_df["unit_number"].unique()), index=80)
    eng = cycle_pred[cycle_pred["unit"] == unit]
    raw = test_raw[test_raw["unit_number"] == unit]
    shown = st.multiselect("Models", P.MODELS, default=["LSTM", "Random Forest"])
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=eng["cycle"], y=eng["true_rul"].clip(upper=P.R_MAX), name="true RUL (capped)",
                             line={"color": "black", "dash": "dot"}))
    for m in shown:
        y = eng[m].rolling(3, min_periods=1).median() if smooth else eng[m]
        fig.add_trace(go.Scatter(x=eng["cycle"], y=y, name=m, line={"color": COLORS[m]}))
    fig.add_hline(y=threshold, line_dash="dash", line_color="#C44E52", annotation_text=f"τ + m = {threshold:.0f}")
    fig.add_hline(y=tau, line_dash="dot", line_color="#DD8452", annotation_text=f"τ = {tau}")
    fig.update_layout(title=f"Engine {unit}: predicted against true RUL", xaxis_title="cycle",
                      yaxis_title="RUL (cycles)", yaxis_range=[0, P.R_MAX + 15], height=420)
    st.plotly_chart(fig, width="stretch")
    st.caption(f"Predictions before cycle {predictor.L} use an edge-padded window and are less reliable.")

    sensors = st.multiselect("Sensors (raw units)", P.FEATURES, default=["s_11", "s_4", "s_12"],
                             format_func=lambda s: f"{s} {P.SENSOR_NAMES[s][0]} ({P.SENSOR_NAMES[s][1]})")
    if sensors:
        cols = st.columns(min(3, len(sensors)))
        for i, s in enumerate(sensors):
            f = px.line(raw, x="time_cycles", y=s, title=f"{s} {P.SENSOR_NAMES[s][0]} [{P.SENSOR_NAMES[s][2]}]")
            f.update_traces(line_color="grey")
            f.update_layout(height=260, margin={"t": 40, "b": 10})
            cols[i % len(cols)].plotly_chart(f, width="stretch")


# ---------------------------------------------------------------
# 3. Maintenance policy: outcomes of the threshold rule over the fleet
# ---------------------------------------------------------------
with tabs[2]:
    st.subheader("Rule: schedule removal at the first cycle with predicted RUL ≤ τ + m")
    res = P.simulate_policy(cycle_pred, model_choice, threshold, tau=tau, smooth=smooth)
    counts = res["outcome"].value_counts().reindex(OUTCOME_COLORS, fill_value=0)
    timely = res[res["outcome"] == "timely"]
    c = st.columns(5)
    c[0].metric("Timely", int(counts["timely"]))
    c[1].metric("Late", int(counts["late"]), help="alarm raised with less than τ cycles left")
    c[2].metric("Missed", int(counts["missed"]), help="no alarm although the engine is inside τ at its last cycle")
    c[3].metric("Not yet due", int(counts["not yet due"]))
    c[4].metric("Life given up / removal", f"{timely['cycles given up'].mean():.1f} cycles" if len(timely) else "n/a")

    left, right = st.columns(2)
    with left:
        # Same rule for all models with their own validation margins (or the manual margin)
        rows = []
        for m in P.MODELS:
            mm = margins[m] if use_val_margin else margin
            r = P.simulate_policy(cycle_pred, m, tau + mm, tau=tau, smooth=smooth)
            t = r[r["outcome"] == "timely"]
            rows.append({"model": m, "margin m": mm, "timely": int((r["outcome"] == "timely").sum()),
                         "late + missed": int(r["outcome"].isin(["late", "missed"]).sum()),
                         "life given up": t["cycles given up"].mean() if len(t) else np.nan})
        st.markdown("**All models under the same rule**")
        st.dataframe(pd.DataFrame(rows).round(1), hide_index=True, width="stretch")
        fig = px.histogram(timely, x="cycles given up", nbins=20, title="Life given up per timely removal",
                           color_discrete_sequence=[COLORS[model_choice]])
        st.plotly_chart(fig, width="stretch")
    with right:
        sweep = []
        for mm in np.arange(0, 41, 2.5):
            r = P.simulate_policy(cycle_pred, model_choice, tau + mm, tau=tau, smooth=smooth)
            t = r[r["outcome"] == "timely"]
            sweep.append({"margin": mm, "late + missed": int(r["outcome"].isin(["late", "missed"]).sum()),
                          "life given up": t["cycles given up"].mean()})
        sweep = pd.DataFrame(sweep)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=sweep["margin"], y=sweep["late + missed"], name="late + missed (engines)",
                                 line={"color": "#C44E52"}))
        fig.add_trace(go.Scatter(x=sweep["margin"], y=sweep["life given up"], name="life given up (cycles)",
                                 line={"color": "#4C72B0"}, yaxis="y2"))
        fig.add_vline(x=margin, line_dash="dot", annotation_text="current m")
        fig.update_layout(title=f"Safety against economy ({model_choice})", xaxis_title="safety margin m (cycles)",
                          yaxis={"title": "engines late or missed"},
                          yaxis2={"title": "cycles given up", "overlaying": "y", "side": "right"},
                          legend={"orientation": "h", "y": -0.25}, height=420)
        st.plotly_chart(fig, width="stretch")
    with st.expander("Per-engine outcomes"):
        st.dataframe(res.round(1), hide_index=True, width="stretch")


# ---------------------------------------------------------------
# 4. Live monitor: stream one engine cycle by cycle
# ---------------------------------------------------------------
with tabs[3]:
    st.subheader("Streaming simulation (OpenTelemetry / Grafana style)")
    st.caption("Each step feeds one new flight cycle to the model, as a telemetry pipeline would. "
               "Records use OpenTelemetry-like metric names; in production a collector would export them to a "
               "time-series store and Grafana would draw this panel and fire the alert.")
    c1, c2, c3 = st.columns(3)
    s_unit = c1.selectbox("Engine to stream", sorted(te_df["unit_number"].unique()), index=80, key="stream_unit")
    speed = c2.select_slider("Delay per cycle (s)", [0.0, 0.01, 0.03, 0.1], value=0.01)
    start = c3.button("▶ Start stream", type="primary")
    eng = cycle_pred[cycle_pred["unit"] == s_unit].reset_index(drop=True)
    raw = test_raw[test_raw["unit_number"] == s_unit].reset_index(drop=True)
    banner, chart, kpis, log_box = st.empty(), st.empty(), st.empty(), st.empty()

    def render(k):
        # Draw the dashboard state after k cycles have arrived.
        part = eng.iloc[:k]
        health = part[model_choice].rolling(3, min_periods=1).median()
        alert_rows = part[(health <= threshold).to_numpy() & (part["cycle"] >= predictor.L).to_numpy()]
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=part["cycle"], y=part[model_choice], name="raw prediction",
                                 line={"color": COLORS[model_choice]}, opacity=0.35))
        fig.add_trace(go.Scatter(x=part["cycle"], y=health, name="health indicator", line={"color": COLORS[model_choice], "width": 3}))
        fig.add_hline(y=threshold, line_dash="dash", line_color="#C44E52", annotation_text="alarm threshold")
        if len(alert_rows):
            fig.add_vline(x=int(alert_rows["cycle"].iloc[0]), line_color="#C44E52", line_width=2)
        fig.update_layout(xaxis_range=[0, eng["cycle"].max() + 5], yaxis_range=[0, P.R_MAX + 15], height=380,
                          xaxis_title="cycle", yaxis_title="RUL (cycles)", margin={"t": 20})
        chart.plotly_chart(fig, width="stretch", key=f"live_{k}")
        latest = part.iloc[-1]
        record = {"engine.id": int(s_unit), "cycle": int(latest["cycle"]),
                  "engine.rul.predicted": round(float(latest[model_choice]), 1),
                  "engine.health_indicator": round(float(health.iloc[-1]), 1),
                  "sensor.ps30_psia": round(float(raw.loc[k - 1, "s_11"]), 2),
                  "alert": bool(len(alert_rows))}
        cols = kpis.columns(3)
        cols[0].metric("Cycle", record["cycle"])
        cols[1].metric("Health indicator (RUL)", f"{record['engine.health_indicator']:.0f}")
        cols[2].metric("Ps30 (psia)", record["sensor.ps30_psia"])
        log_box.code(json.dumps(record), language="json")
        if len(alert_rows):
            a = alert_rows.iloc[0]
            banner.error(f"ALERT at cycle {int(a['cycle'])}: health indicator ≤ {threshold:.1f}. "
                         f"Schedule engine removal. (True RUL at alert: {a['true_rul']:.0f} cycles)")
        else:
            banner.success("Engine healthy: no alert")

    if start:
        for k in range(1, len(eng) + 1):
            render(k)
            if speed:
                time.sleep(speed)
    else:
        render(len(eng))


# ---------------------------------------------------------------
# 5. Model comparison on the official test protocol
# ---------------------------------------------------------------
with tabs[4]:
    st.subheader("Official FD001 test protocol: prediction at each engine's last cycle")
    table = pd.DataFrame({m: P.regression_metrics(test_rul, last[m]) for m in P.MODELS}).T
    table["train time (s)"] = pd.Series(predictor.meta["train_time_s"])
    st.dataframe(table.round(3), width="stretch")
    c1, c2 = st.columns(2)
    with c1:
        long = last.melt(id_vars=["unit", "true_rul"], value_vars=P.MODELS, var_name="model", value_name="predicted")
        fig = px.scatter(long, x="true_rul", y="predicted", color="model", color_discrete_map=COLORS,
                         hover_data=["unit"], title="Predicted against true RUL")
        fig.add_shape(type="line", x0=0, y0=0, x1=150, y1=150, line={"color": "black"})
        st.plotly_chart(fig, width="stretch")
    with c2:
        long["error"] = long["predicted"] - long["true_rul"]
        long["true RUL range"] = pd.cut(long["true_rul"], [0, 25, 50, 125, np.inf],
                                        labels=["0-25", "25-50", "50-125", ">125"], include_lowest=True).astype(str)
        by = long.groupby(["model", "true RUL range"])["error"].apply(lambda e: e.abs().mean()).reset_index(name="MAE")
        fig = px.bar(by, x="true RUL range", y="MAE", color="model", barmode="group", color_discrete_map=COLORS,
                     category_orders={"true RUL range": ["0-25", "25-50", "50-125", ">125"]},
                     title="MAE by true-RUL range (cycles)")
        st.plotly_chart(fig, width="stretch")
    st.caption("Near failure (true RUL 0 to 25) the LSTM is the most accurate model, which is what drives "
               "its smaller safety margin. Above the cap of 125 every model underestimates by design.")


# ---------------------------------------------------------------
# 6. Score your own data: upload an engine history in C-MAPSS format
# ---------------------------------------------------------------
with tabs[5]:
    st.subheader("Predict RUL for an uploaded engine history")
    st.markdown("Upload a C-MAPSS style file: either the raw NASA text format (26 space-separated columns, no "
                "header) or a CSV with columns `unit_number`, `time_cycles` and `s_1` to `s_21`. "
                "The model scales readings with the training-engine scaler and predicts every cycle.")
    up = st.file_uploader("Engine history", type=["txt", "csv"])
    demo = st.checkbox("Or use a validation engine from the training set (not seen during training)")
    frame = None
    if up is not None:
        text = up.getvalue().decode("utf-8", errors="replace")
        if "unit_number" in text.splitlines()[0]:
            frame = pd.read_csv(io.StringIO(text))
        else:
            frame = pd.read_csv(io.StringIO(text), sep=r"\s+", header=None).dropna(axis=1, how="all")
            frame.columns = P.RAW_COLS
    elif demo:
        v_unit = st.selectbox("Validation engine", sorted(va_df["unit_number"].unique()))
        frame = train_raw[train_raw["unit_number"] == v_unit]
    if frame is not None:
        missing = [c for c in ["unit_number", "time_cycles"] + P.FEATURES if c not in frame.columns]
        if missing:
            st.error(f"Missing columns: {missing}")
        else:
            for u, g in frame.groupby("unit_number"):
                g = g.sort_values("time_cycles")
                pred = predictor.predict_history(predictor.scale(g))
                pred.insert(0, "cycle", g["time_cycles"].to_numpy())
                fig = go.Figure()
                for m in P.MODELS:
                    fig.add_trace(go.Scatter(x=pred["cycle"], y=pred[m], name=m, line={"color": COLORS[m]}))
                if "RUL" in g.columns:
                    fig.add_trace(go.Scatter(x=g["time_cycles"], y=np.minimum(g["RUL"], P.R_MAX),
                                             name="true RUL (capped)", line={"color": "black", "dash": "dot"}))
                fig.add_hline(y=threshold, line_dash="dash", line_color="#C44E52")
                fig.update_layout(title=f"Engine {u}: latest {model_choice} prediction "
                                        f"{pred[model_choice].iloc[-1]:.0f} cycles", height=360,
                                  xaxis_title="cycle", yaxis_title="RUL (cycles)")
                st.plotly_chart(fig, width="stretch")
                st.download_button(f"Download predictions for engine {u}", pred.round(2).to_csv(index=False),
                                   file_name=f"engine_{u}_rul.csv")


# ---------------------------------------------------------------
# 7. About: models, settings and sources
# ---------------------------------------------------------------
with tabs[6]:
    cfg = predictor.meta["final_config"]
    st.markdown(f"""
**Models** (same pipeline, seed and settings as the course notebook, so the numbers match it)
- LSTM: {cfg['layers']} layer, {cfg['units']} units, dropout {cfg['dropout']}, learning rate {cfg['lr']:g},
  window L = {cfg['window']} cycles; target scaled to y / 125 during training.
- Random Forest: 300 trees, min samples per leaf 5, max features 0.5, on 56 window features (L = 30).
- Linear Regression on the same 56 features.

**Target and split**: capped RUL y = min(RUL, 125); 80 training and 20 validation engines (seed 42);
min-max scaling fit on training engines only.

**Safety margin**: 95th percentile of (prediction minus truth) on validation windows with true RUL ≤ τ + 30
(computed for τ = 20). Margins: {", ".join(f"{k} {v:.1f}" for k, v in margins.items())} cycles.

**Data** (downloaded from public URLs on first start): course CSV
`{P.COURSE_CSV_URL}` and NASA archive `{P.NASA_ZIP_URL}`.
Saxena, A., Goebel, K., Simon, D., Eklund, N. (2008). Damage propagation modeling for aircraft engine
run-to-failure simulation. PHM 2008. doi:10.1109/PHM.2008.4711414

Models trained {predictor.meta['trained_at']} with TensorFlow {predictor.meta['tf_version']}.
""")
    if st.button("Retrain models"):
        P.train_all(progress=st.write)
        st.cache_resource.clear()
        st.cache_data.clear()
        st.rerun()
