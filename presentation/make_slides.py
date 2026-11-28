"""Build the final presentation (ISE518_G7_Presentation.pptx) with python-pptx.

Usage, from the repository root:  python presentation/make_slides.py   (needs python-pptx and Pillow)
Figures come from report/figures/ (exported from the executed notebook and the dashboard).
Every number on the slides is taken from the notebook outputs (FAST_MODE run).
"""
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "report" / "figures"
OUT = Path(__file__).resolve().parent / "ISE518_G7_Presentation.pptx"

NAVY = RGBColor(0x1F, 0x2A, 0x44)
BLUE = RGBColor(0x4C, 0x72, 0xB0)
RED = RGBColor(0xC4, 0x4E, 0x52)
GREEN = RGBColor(0x55, 0xA8, 0x68)
GREY = RGBColor(0x5A, 0x5A, 0x5A)
LIGHT = RGBColor(0xF2, 0xF4, 0xF8)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
W, H = prs.slide_width, prs.slide_height
BLANK = prs.slide_layouts[6]
slide_no = [0]

REPO_URL = "github.com/mohammedgalanazi/ISE518_G7"

# Notebook section and time budget (minutes) for each slide, shown in the footer and the speaker notes,
# so the talk doubles as a guided walkthrough of the notebook. The budgets add up to about 12 minutes.
PLAN = {
    "Roadmap: a walkthrough of one notebook": ("Header", 0.5),
    "The problem: when should an engine come off wing?": ("1.1 to 1.3", 1.0),
    "Problem characterization: P-diagram and challenges": ("1.4 to 1.6", 0.75),
    "Related work (2020 to 2025) and the gaps we target": ("1.8", 0.75),
    "Data: NASA C-MAPSS FD001, loaded from public URLs": ("2.1 to 2.3", 1.0),
    "Preparation pipeline (fit on training engines only)": ("2.4 to 2.6", 1.0),
    "Models and LSTM experiments (validation engines only)": ("3.1 to 3.5", 1.25),
    "Official test results: LSTM and Random Forest tie overall": ("4.1, 4.2", 1.0),
    "Where it matters: the LSTM is best close to failure": ("4.3 to 4.5", 1.0),
    "What drives the predictions? Permutation importance": ("4.6", 0.5),
    "From prediction to decision: remove when RUL ≤ τ + m": ("5.1, 5.2", 1.0),
    "Observability: streaming monitor and web dashboard": ("5.6", 0.5),
    "Engineering recommendations": ("5.3", 0.75),
    "Limitations and what is needed before deployment": ("4.9, 5.4", 0.5),
    "AI use and reflection": ("6", 0.5),
    "Conclusion": ("5.5", 0.5),
}


def add_text(slide, x, y, w, h, text, size=18, bold=False, color=NAVY, align=PP_ALIGN.LEFT):
    # One text box; `text` may be a string or a list of paragraphs.
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, line in enumerate(text if isinstance(text, list) else [text]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.alignment = align
        p.font.size, p.font.bold, p.font.color.rgb = Pt(size), bold, color
    return box


def bullets(slide, x, y, w, h, items, size=18):
    # Bulleted list; an item starting with "-" is indented one level.
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        sub = item.startswith("-")
        text = item.lstrip("- ")
        p.text = ("    ◦ " if sub else "• ") + text
        p.font.size = Pt(size - 3 if sub else size)
        p.font.color.rgb = GREY if sub else NAVY
        p.space_after = Pt(6)
    return box


def picture(slide, name, x, y, max_w, max_h):
    # Insert a figure scaled to fit the box, centered horizontally in it.
    path = FIG / name
    iw, ih = Image.open(path).size
    scale = min(max_w / iw, max_h / ih)
    w, h = int(iw * scale), int(ih * scale)
    slide.shapes.add_picture(str(path), x + (max_w - w) // 2, y, w, h)


def table(slide, x, y, w, rows, col_w=None, size=14, highlight=None):
    # Simple table; first row is the header; `highlight` is a set of (row, col) cells to bold in blue.
    shape = slide.shapes.add_table(len(rows), len(rows[0]), x, y, w, Inches(0.4) * len(rows))
    t = shape.table
    for c, cw in enumerate(col_w or []):
        t.columns[c].width = Inches(cw)
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = t.cell(r, c)
            cell.text = str(val)
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(size)
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            if r == 0:
                cell.fill.solid()
                cell.fill.fore_color.rgb = NAVY
                p.font.color.rgb, p.font.bold = WHITE, True
            else:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT if r % 2 else WHITE
                p.font.color.rgb = NAVY
                if highlight and (r, c) in highlight:
                    p.font.bold, p.font.color.rgb = True, BLUE
    return t


def new_slide(title, notes=""):
    # Slide with a navy title bar, a slide number and speaker notes.
    slide_no[0] += 1
    s = prs.slides.add_slide(BLANK)
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, Inches(1.0))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    add_text(s, Inches(0.5), Inches(0.18), Inches(12.3), Inches(0.7), title, size=28, bold=True, color=WHITE)
    add_text(s, Inches(11.3), Inches(7.05), Inches(1.8), Inches(0.35), f"G7 · {slide_no[0]}", size=11,
             color=GREY, align=PP_ALIGN.RIGHT)
    sec, mins = PLAN[title]
    add_text(s, Inches(0.5), Inches(7.05), Inches(6), Inches(0.35), ("Notebook header" if sec == "Header" else f"Notebook section {sec}"), size=11, color=GREY)
    s.notes_slide.notes_text_frame.text = f"[Notebook section {sec} · about {mins:g} min] {notes}"
    return s


def callout(slide, x, y, w, h, text, color=BLUE, size=18):
    # Colored box with a key message.
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    box.fill.solid()
    box.fill.fore_color.rgb = color
    box.line.fill.background()
    tf = box.text_frame
    tf.word_wrap = True
    tf.paragraphs[0].text = text
    tf.paragraphs[0].font.size, tf.paragraphs[0].font.bold = Pt(size), True
    tf.paragraphs[0].font.color.rgb = WHITE
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER


# ---------------------------------------------------------------- 1. Title
s = prs.slides.add_slide(BLANK)
slide_no[0] += 1
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()
add_text(s, Inches(0.8), Inches(1.6), Inches(11.7), Inches(1.6),
         ["Predictive Maintenance for Aircraft Engines", "Remaining Useful Life Prediction from Multivariate Sensor Data"],
         size=36, bold=True, color=WHITE)
add_text(s, Inches(0.8), Inches(3.6), Inches(11.7), Inches(0.5),
         "LSTM against Random Forest and Linear Regression on NASA C-MAPSS FD001, turned into maintenance decisions",
         size=20, color=RGBColor(0xC9, 0xD3, 0xE6))
add_text(s, Inches(0.8), Inches(5.0), Inches(11.7), Inches(1.6),
         ["Group 7: Mohammed Alanazi (G202613400), Fahad Rajhi (G202613320)",
          "ISE 518: Data Analytics for Reliability and Maintenance · Dr. Alaa Khamis · KFUPM, Fall 2026"],
         size=18, color=WHITE)
s.notes_slide.notes_text_frame.text = (
    "Introduce the team and the question: can we predict how many flight cycles an engine has left, and can "
    "that prediction tell maintenance planners when to remove it? Mention that everything shown comes from one "
    "reproducible notebook that downloads the data from public URLs. [about 0.5 min; whole talk about 12 min]")

# ---------------------------------------------------------------- Roadmap
s = new_slide("Roadmap: a walkthrough of one notebook",
              "Say that the single deliverable is one notebook that runs end to end in Google Colab with no setup, "
              "and that the talk follows its six sections in order. Each slide footer names the notebook section.")
table(s, Inches(0.5), Inches(1.3), Inches(12.3), [
    ["Notebook section", "Question it answers", "Key output"],
    ["1. Problem description", "Why predict RUL, and how is it formulated?", "P-diagram, 5 reviewed papers, gaps"],
    ["2. Data exploration and preparation", "What is in the data and how is leakage avoided?", "14 sensors, split by engine, windows"],
    ["3. Analytics and modeling", "Which model, and which settings?", "LSTM experiments, 2 baselines"],
    ["4. Evaluation and results", "How good is it, and where does it fail?", "Test metrics, error by RUL range"],
    ["5. Engineering interpretation", "What should a maintenance planner do?", "Removal rule with safety margin"],
    ["6. AI use and reflection", "How was AI used and checked?", "Verified, modified, rejected outputs"],
], col_w=[3.9, 4.6, 3.8], size=16)
callout(s, Inches(0.5), Inches(4.95), Inches(12.3), Inches(0.8),
        "One link, one click: opens in Google Colab, loads the data from public URLs, Runtime → Run all")
bullets(s, Inches(0.5), Inches(5.95), Inches(12.3), Inches(1.1), [
    f"Repository: {REPO_URL} (notebook, setup, slides, report, dashboard, AI use log)",
    "Fixed seeds and deterministic TensorFlow ops: the run is reproducible",
], size=17)

# ---------------------------------------------------------------- 2. Problem
s = new_slide("The problem: when should an engine come off wing?",
              "Explain RUL and the P-F interval. Sources: Oliver Wyman 2026, Aviation Week 2026, FLYING 2025 "
              "(Boeing AOG estimate), NTSB AAR-19/03.")
bullets(s, Inches(0.5), Inches(1.3), Inches(7.3), Inches(5.5), [
    "Remaining useful life (RUL): flight cycles an engine can still complete before failure",
    "Goal: predict RUL from sensor history and schedule removal inside the P-F interval",
    "-after degradation is detectable, before functional failure",
    "Fixed intervals either waste useful life or accept failure risk",
    "Late prediction = safety risk; early prediction = wasted life and cost",
], size=20)
add_text(s, Inches(8.2), Inches(1.3), Inches(4.7), Inches(0.5), "Why it matters", size=20, bold=True, color=BLUE)
bullets(s, Inches(8.2), Inches(1.9), Inches(4.7), Inches(5), [
    "Global MRO demand: USD 136 billion in 2025 [Oliver Wyman]",
    "Engines: 53% of the USD 139 billion aftermarket in 2026 [Aviation Week]",
    "Aircraft on ground: USD 10,000 to 20,000 per hour, up to 100,000 [FLYING]",
    "Southwest 1380 (2018): undetected fan-blade crack, one fatality [NTSB]",
], size=16)

# ---------------------------------------------------------------- 3. P-diagram
s = new_slide("Problem characterization: P-diagram and challenges",
              "Walk through signal, control and noise factors. The challenges drive every design choice that follows: "
              "capped label, sensor selection, split by engine, asymmetric metric.")
picture(s, "pdiagram.png", Inches(0.4), Inches(1.15), Inches(12.5), Inches(3.6))
bullets(s, Inches(0.5), Inches(4.9), Inches(12.3), Inches(2.2), [
    "Latent health and unknown degradation onset: a capped (piecewise-linear) label is assumed",
    "21 noisy, partly redundant sensors (7 constant in FD001); lifetimes 128 to 362 cycles; test histories as short as 31",
    "Asymmetric cost of errors and only 100 run-to-failure training engines",
], size=17)

# ---------------------------------------------------------------- 4. Literature
s = new_slide("Related work (2020 to 2025) and the gaps we target",
              "Five papers, details checked against Crossref. We do not compare our RMSE with theirs because "
              "subsets, caps and test protocols differ.")
table(s, Inches(0.5), Inches(1.3), Inches(12.3), [
    ["Paper", "Technique", "Gap we address"],
    ["Chen et al. 2021", "LSTM + attention + handcrafted features", "Cost against simple baselines"],
    ["Hong et al. 2020", "CNN-LSTM-BiLSTM + SHAP", "Interpretability of the deep model"],
    ["Mo et al. 2021", "Transformer + gated convolution", "Is a simpler model good enough?"],
    ["Asif et al. 2022", "Sensor selection + piecewise label + LSTM", "Late (unsafe) errors analyzed separately"],
    ["de Pater et al. 2022", "1D CNN + alarm policy + scheduling", "Simple threshold rule with a safety margin"],
], col_w=[2.6, 5.0, 4.7], size=16)
callout(s, Inches(0.5), Inches(4.4), Inches(12.3), Inches(0.9),
        "Our contribution: strong baselines with measured cost, explanation, late-error analysis, and a maintenance policy")
bullets(s, Inches(0.5), Inches(5.5), Inches(12.3), Inches(1.5), [
    "Plus an optional observability extension: streaming simulation and an interactive dashboard",
], size=17)

# ---------------------------------------------------------------- 5. Data
s = new_slide("Data: NASA C-MAPSS FD001, loaded from public URLs",
              "Course CSV for training (identical to train_FD001.txt), NASA archive for the official test set. "
              "Point at the grey bars: constant sensors. Strongest correlation is Ps30 (s_11), about -0.70.")
bullets(s, Inches(0.5), Inches(1.3), Inches(5.2), Inches(5.5), [
    "100 training engines (20,631 cycles), 100 test engines",
    "1 operating condition, 1 fault mode (HPC)",
    "No missing values, no duplicates; RUL column verified",
    "True test RUL 7 to 145 cycles; 11 engines above the cap",
    "6 sensors constant, s_6 has only 2 values",
    "14 informative sensors kept",
    "-strongly collinear groups (e.g. core speeds, 0.96)",
], size=18)
picture(s, "sensor_variability.png", Inches(5.8), Inches(1.4), Inches(7.2), Inches(3.2))
picture(s, "lifetimes.png", Inches(6.4), Inches(4.7), Inches(6.0), Inches(2.4))

# ---------------------------------------------------------------- 6. Pipeline
s = new_slide("Preparation pipeline (fit on training engines only)",
              "Emphasize leakage control: split by engine, scaler fit on training engines, test used once.")
steps = ["14 sensors", "Cap RUL\nat 125", "Split by\nengine", "Min-max\nscaling", "Windows\nof L", "LSTM or\nfeatures"]
for i, label in enumerate(steps):
    x = Inches(0.4 + i * 2.15)
    box = s.shapes.add_shape(MSO_SHAPE.CHEVRON if i else MSO_SHAPE.PENTAGON, x, Inches(1.5), Inches(2.1), Inches(1.2))
    box.fill.solid()
    box.fill.fore_color.rgb = BLUE if i < 5 else GREEN
    box.line.fill.background()
    box.text_frame.paragraphs[0].text = label
    box.text_frame.paragraphs[0].font.size = Pt(14)
    box.text_frame.word_wrap = False
    box.text_frame.paragraphs[0].font.bold = True
    box.text_frame.paragraphs[0].font.color.rgb = WHITE
    box.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
picture(s, "capped_rul.png", Inches(0.4), Inches(3.0), Inches(6.3), Inches(3.2))
bullets(s, Inches(7.0), Inches(3.1), Inches(6.0), Inches(4), [
    "Capped target y = min(RUL, 125): early life shows no degradation",
    "Split by engine (seed 42): neighboring cycles never leak across sets",
    "Baseline features per sensor: last, mean, std, slope (14 x 4 = 56)",
    "Test: last window of each engine, scored against RUL_FD001.txt",
], size=17)

# ---------------------------------------------------------------- 7. Models and experiments
s = new_slide("Models and LSTM experiments (validation engines only)",
              "One factor at a time. Window length mattered most. A second layer overfit. Learning rate mostly "
              "changed training time. Mention the rejected first version: on the raw target it did not converge; "
              "scaling the target to y/125 fixed it.")
bullets(s, Inches(0.5), Inches(1.3), Inches(5.0), Inches(5.5), [
    "LSTM: 1 layer, 64 units, dropout 0.2, Adam, early stopping (20,289 parameters)",
    "Target scaled to y/125 (raw target failed to converge)",
    "Baselines on 56 window features:",
    "-Random Forest (300 trees)",
    "-Linear Regression",
    "Selected: L = 40, lr = 1e-3, 1 layer (val RMSE 12.2)",
], size=18)
picture(s, "experiments.png", Inches(5.6), Inches(1.3), Inches(7.4), Inches(2.6))
table(s, Inches(5.8), Inches(4.2), Inches(7.0), [
    ["Factor", "Values", "Validation RMSE"],
    ["Window L", "20 / 30 / 40", "15.3 / 13.8 / 12.2"],
    ["Layers", "1 / 2", "13.8 / 15.2"],
    ["Learning rate", "1e-2 / 1e-3 / 1e-4", "13.4 / 13.8 / 14.4"],
], col_w=[1.8, 2.4, 2.8], size=15, highlight={(1, 2)})

# ---------------------------------------------------------------- 8. Test results
s = new_slide("Official test results: LSTM and Random Forest tie overall",
              "Gap of half a cycle is within the LSTM seed variation (14.06 +/- 0.30 vs 13.54 +/- 0.04). "
              "Scoring against the capped truth lowers every RMSE by 1.2 to 1.4 cycles: that part is the label cap.")
table(s, Inches(0.5), Inches(1.3), Inches(12.3), [
    ["Model", "MAE", "RMSE", "R²", "PHM08", "Seeds (RMSE)", "Train time"],
    ["LSTM", "9.93", "13.86", "0.889", "330", "14.06 ± 0.30", "~1 min"],
    ["Random Forest", "10.27", "13.58", "0.893", "262", "13.54 ± 0.04", "~2.5 s"],
    ["Linear Regression", "12.66", "16.13", "0.849", "414", "deterministic", "<0.1 s"],
], col_w=[2.6, 1.3, 1.3, 1.3, 1.4, 2.4, 2.0], size=16, highlight={(1, 1), (2, 2), (2, 3), (2, 4)})
picture(s, "pred_vs_true.png", Inches(0.5), Inches(3.2), Inches(12.3), Inches(3.9))

# ---------------------------------------------------------------- 9. Error by range
s = new_slide("Where it matters: the LSTM is best close to failure",
              "This is the key result. Removal decisions are taken when RUL is small. LSTM MAE 2.0 vs 3.6 vs 10.0 "
              "for the 19 engines with at most 25 cycles left. Linear Regression is late by about 11 cycles at 25 to 50.")
picture(s, "error_by_range.png", Inches(0.4), Inches(1.2), Inches(8.2), Inches(2.6))
table(s, Inches(8.8), Inches(1.3), Inches(4.2), [
    ["True RUL", "LSTM", "RF", "LR"],
    ["0 to 25", "2.0", "3.6", "10.0"],
    ["25 to 50", "4.5", "6.3", "11.4"],
    ["50 to 125", "11.9", "11.5", "11.2"],
    ["> 125", "20.6", "20.4", "26.0"],
], col_w=[1.4, 0.95, 0.95, 0.9], size=15, highlight={(1, 1), (2, 1)})
add_text(s, Inches(8.8), Inches(3.4), Inches(4.2), Inches(0.4), "MAE in cycles", size=12, color=GREY)
callout(s, Inches(0.5), Inches(4.2), Inches(12.3), Inches(0.8),
        "Nearly twice as accurate as the Random Forest for engines within 25 cycles of failure", color=GREEN)
bullets(s, Inches(0.5), Inches(5.2), Inches(12.3), Inches(2), [
    "Worst cases are hard engines, not model bugs: 67 and 79 look healthier than they are (late), 93 looks worn (early)",
    "Above the cap every model is early by about 20 cycles by design",
], size=17)

# ---------------------------------------------------------------- 10. Interpretability
s = new_slide("What drives the predictions? Permutation importance",
              "Shuffle one sensor's whole sequence across validation windows and measure the RMSE increase. "
              "Read importance per sensor group because the sensors are collinear.")
picture(s, "permutation_importance.png", Inches(0.4), Inches(1.2), Inches(7.0), Inches(5.9))
bullets(s, Inches(7.6), Inches(1.4), Inches(5.4), Inches(5.5), [
    "Both models rely on HPC outlet conditions and core speed",
    "-LSTM: P30 (s_7), NRc (s_14), T50 (s_4)",
    "-RF: T30 (s_3), Nc (s_9), NRc (s_14), Ps30 (s_11)",
    "Physically plausible for the HPC fault in FD001",
    "Models pick different members of redundant groups",
    "LSTM spreads reliance more evenly: less dependent on any single sensor",
], size=18)

# ---------------------------------------------------------------- 11. Policy
s = new_slide("From prediction to decision: remove when RUL ≤ τ + m",
              "tau = 20 cycles lead time. Margin m = 95th percentile of validation errors near failure, so the test "
              "set is never used. Without margin 7 to 8 engines are late or missed. With margins none are. The LSTM "
              "needs the smallest margin, so it gives up the least life. Only 26 to 30 engines reached the decision "
              "zone, so zero late alarms is a small-sample result.")
table(s, Inches(0.5), Inches(1.3), Inches(6.2), [
    ["Model", "Margin m", "Late / missed", "Life given up"],
    ["LSTM, no margin", "0", "7", "1.4"],
    ["LSTM", "12.4", "0", "9.9"],
    ["Random Forest", "18.3", "0", "14.0"],
    ["Linear Regression", "33.0", "0", "18.1"],
], col_w=[2.3, 1.2, 1.4, 1.3], size=15, highlight={(2, 2), (2, 3)})
add_text(s, Inches(0.5), Inches(3.5), Inches(6.2), Inches(0.4),
         "τ = 20 cycles, 3-cycle moving median, 100 test engines", size=12, color=GREY)
picture(s, "margin_tradeoff.png", Inches(6.9), Inches(1.3), Inches(6.1), Inches(2.4))
callout(s, Inches(0.5), Inches(4.3), Inches(12.3), Inches(0.9),
        "Same safety, least wasted life: the LSTM's near-failure accuracy becomes an economic benefit", color=GREEN)
bullets(s, Inches(0.5), Inches(5.4), Inches(12.3), Inches(1.6), [
    "Point predictions alone are unsafe: always add a margin estimated on validation data",
    "Smoothing cut the life given up by about 1 to 2.5 cycles per removal at no safety cost",
], size=17)

# ---------------------------------------------------------------- 12. Dashboard
s = new_slide("Observability: streaming monitor and web dashboard",
              "Optional extension. Live demo only if time allows: streamlit run dashboard/app.py. The dashboard reproduces the notebook "
              "results exactly. Engine 81: alert at cycle 194 with 27 cycles of true RUL left, above the 20-cycle "
              "lead time. Records use OpenTelemetry-style names; Grafana would draw the panel.")
picture(s, "dashboard_live.png", Inches(0.3), Inches(1.2), Inches(6.4), Inches(4.1))
picture(s, "dashboard_fleet.png", Inches(6.7), Inches(1.2), Inches(6.4), Inches(4.1))
bullets(s, Inches(0.5), Inches(5.5), Inches(12.3), Inches(1.6), [
    "Streamlit app on the same models: fleet status, engine explorer, policy simulator, live monitor, upload scoring",
    "Engine 81 streamed cycle by cycle: alert at cycle 194 with 27 cycles of true RUL left",
], size=17)

# ---------------------------------------------------------------- 13. Recommendations
s = new_slide("Engineering recommendations",
              "These are the actionable takeaways for a maintenance organization.")
bullets(s, Inches(0.5), Inches(1.3), Inches(12.3), Inches(5.8), [
    "Never act on raw predictions: add a validation-based safety margin and review it at every retraining",
    "Deploy the LSTM for removal decisions; keep the Random Forest as a fast, stable second opinion",
    "-disagreement between the two flags engines for engineering review; do not use Linear Regression",
    "Smooth predictions or require several consecutive threshold crossings",
    "Set τ from real logistics lead time; use a higher error percentile if late removals are very costly",
    "Monitor in service: track errors after removal, watch sensor drift, retrain when the fleet changes",
    "Flag engines with short histories or atypical sensor levels (like 67 and 79) for manual review",
], size=19)

# ---------------------------------------------------------------- 14. Limitations
s = new_slide("Limitations and what is needed before deployment",
              "Be candid: simulated data and a single regime. The validation and test rankings of LSTM and RF "
              "disagreed, a direct consequence of only 20 validation engines.")
add_text(s, Inches(0.5), Inches(1.3), Inches(6), Inches(0.5), "Limitations", size=20, bold=True, color=RED)
bullets(s, Inches(0.5), Inches(1.9), Inches(6.0), Inches(5), [
    "Simulated data, one regime, one fault mode",
    "Untuned cap adds 1.2 to 1.4 cycles of RMSE",
    "Small data: validation and test rankings disagreed",
    "One seed per configuration in the default run",
    "Point predictions without uncertainty",
], size=18)
add_text(s, Inches(6.9), Inches(1.3), Inches(6), Inches(0.5), "Before deployment / future work", size=20, bold=True,
         color=GREEN)
bullets(s, Inches(6.9), Inches(1.9), Inches(6.0), Inches(5), [
    "Real fleet data with maintenance records",
    "FD002 to FD004 with regime-wise normalization",
    "Uncertainty (MC dropout, ensembles) for per-engine margins",
    "Robustness to sensor drift and missing data",
    "Link alarms to slot scheduling (de Pater et al.)",
    "Real OpenTelemetry Collector and Grafana",
], size=18)

# ---------------------------------------------------------------- AI use
s = new_slide("AI use and reflection",
              "Be transparent: AI wrote first drafts of code and text. Give the concrete examples of rejection and "
              "correction, then say what each team member personally verified (notebook Section 6.4).")
table(s, Inches(0.5), Inches(1.3), Inches(12.3), [
    ["AI output", "How it was checked", "Outcome"],
    ["First LSTM (raw RUL target)", "Inspected outputs: worse than Linear Regression, two runs collapsed", "Rejected; target scaled to y/125"],
    ["Window feature function", "Consistency assertion between two code paths", "float32 issue fixed (up to 0.16 cycles)"],
    ["Sensor behavior claims", "Compared with printed statistics and plots", "Two wrong claims corrected"],
    ["Literature entries", "Crossref metadata for all five papers", "No unverified paper numbers quoted"],
    ["Discussion text", "Written after execution, numbers matched to outputs", "\"Twice\" became \"nearly twice\""],
], col_w=[3.3, 5.4, 3.6], size=15)
bullets(s, Inches(0.5), Inches(4.95), Inches(12.3), Inches(2.1), [
    "Tools: Claude (chat) for planning and literature search; Claude Code for code, debugging and drafting",
    "Main failure mode: confident statements written before looking at the data",
    "Rule we followed: code first, inspect outputs and figures, then write the interpretation",
    "Problem formulation, dataset and evaluation protocol were decided by the team (Assignment 2 report)",
], size=17)

# ---------------------------------------------------------------- 15. Conclusion
s = new_slide("Conclusion",
              "Close with the three-line message, then invite questions.")
callout(s, Inches(0.8), Inches(1.5), Inches(11.7), Inches(0.9),
        "Overall: LSTM ≈ Random Forest (RMSE 13.9 vs 13.6) > Linear Regression (16.1)", color=BLUE, size=20)
callout(s, Inches(0.8), Inches(2.7), Inches(11.7), Inches(0.9),
        "Near failure: LSTM MAE 2.0 vs 3.6 vs 10.0 cycles", color=BLUE, size=20)
callout(s, Inches(0.8), Inches(3.9), Inches(11.7), Inches(0.9),
        "Decisions: zero late removals with margins; LSTM wastes least life (9.9 vs 14.0 vs 18.1 cycles)",
        color=GREEN, size=20)
bullets(s, Inches(0.8), Inches(5.2), Inches(11.7), Inches(1.8), [
    "Evaluate RUL models by the decisions they support, not by RMSE alone",
    "Gaps addressed: cost against baselines, interpretability, late-error analysis, a maintenance policy, observability",
], size=18)

# ---------------------------------------------------------------- 16. Thank you
s = prs.slides.add_slide(BLANK)
slide_no[0] += 1
bg = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, W, H)
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()
add_text(s, Inches(0.8), Inches(2.4), Inches(11.7), Inches(1.2), "Thank you. Questions?", size=44, bold=True,
         color=WHITE, align=PP_ALIGN.CENTER)
add_text(s, Inches(0.8), Inches(4.0), Inches(11.7), Inches(1.5),
         [f"Repository and Colab notebook: {REPO_URL}",
          "Notebook: notebook/ISE518_G7_RUL_Prediction.ipynb · Dashboard: streamlit run dashboard/app.py",
          "Data: NASA C-MAPSS (Saxena et al., PHM 2008), via the ISE 518 course repository and data.nasa.gov"],
         size=16, color=RGBColor(0xC9, 0xD3, 0xE6), align=PP_ALIGN.CENTER)

prs.save(OUT)
print(f"Wrote {OUT} ({slide_no[0]} slides)")
