# Predictive Maintenance for Aircraft Engines: RUL Prediction on NASA C-MAPSS

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/mohammedgalanazi/ISE518_G7/blob/main/notebook/ISE518_G7_RUL_Prediction.ipynb)

Course project for **ISE 518: Data Analytics for Reliability and Maintenance**, KFUPM, Fall 2026, instructor Dr. Alaa Khamis.

**Group 7:** Mohammed Alanazi (G202613400) and Fahad Rajhi (G202613320)

The project predicts the Remaining Useful Life (RUL) of turbofan engines from multivariate sensor time series on the NASA C-MAPSS FD001 benchmark. We compare an LSTM network (TensorFlow/Keras) with Random Forest and Linear Regression baselines on MAE, RMSE, R², the asymmetric PHM08 score and computational cost, and the predictions drive a maintenance rule: schedule removal when the predicted RUL drops to the planning lead time plus a safety margin.

## The deliverable: one notebook

**[`notebook/ISE518_G7_RUL_Prediction.ipynb`](notebook/ISE518_G7_RUL_Prediction.ipynb)** is the complete project. We wrote it as the single deliverable, and it contains the problem statement, data exploration, modeling, results, engineering recommendations, references and the AI-use reflection. It is saved with all outputs so it can be read without running it.

### Run it in Google Colab (no setup)

1. Click the **Open in Colab** badge above.
2. Choose **Runtime → Run all**.

That is all. Nothing has to be installed, downloaded, uploaded or mounted, and no account credentials or API keys are used:

- Every library the notebook imports (NumPy, pandas, Matplotlib, seaborn, scikit-learn, TensorFlow) is preinstalled in Colab.
- The data are read inside the code from two public URLs:
  - FD001 training set with RUL, from the course repository: https://raw.githubusercontent.com/Dr-AlaaKhamis/ISE518/main/datasets/nasa_rul.csv
  - Official NASA C-MAPSS archive (test set and true test RUL, about 12 MB): https://data.nasa.gov/docs/legacy/CMAPSSData.zip
- A full run takes roughly 10 to 20 minutes on a standard CPU runtime (about 8 minutes on a 20-core workstation). A GPU is not needed; the notebook trains on the CPU on purpose, for reproducibility.
- `FAST_MODE = True` in the setup cell is the submitted configuration. Setting it to `False` runs a larger experiment grid and takes longer.

We fixed the random seeds and ran TensorFlow with deterministic operations. Small numerical differences from the saved outputs are still possible on other hardware or library versions; the conclusions do not depend on them.

### Run it locally (optional)

Python 3.11 or 3.12 is recommended.

```bash
git clone https://github.com/mohammedgalanazi/ISE518_G7.git
cd ISE518_G7
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
jupyter lab notebook/ISE518_G7_RUL_Prediction.ipynb
```

Then use Kernel, Restart Kernel and Run All Cells. An internet connection is required for the two data URLs.

## Notebook contents

| Section | Content |
|---|---|
| 1. Problem Description and Characterization | Engineering problem, objectives, importance, challenges, mathematical formulation, P-diagram, dataset, literature review (five papers, 2020 to 2025), references |
| 2. Data Exploration and Preparation | Loading from URLs, data quality checks, exploration, sensor selection, capped RUL target, split by engine, scaling fit on training engines only, windows and baseline features |
| 3. Analytics and Modeling | Choice and justification of the LSTM, metrics, implementation, one-factor-at-a-time experiments (layers, learning rate, window length), Random Forest and Linear Regression baselines |
| 4. Evaluation and Results | Official test results, seed robustness, predicted against actual RUL, error analysis by RUL range, worst cases, permutation importance, qualitative comparison, limitations and assumptions |
| 5. Engineering Interpretation and Recommendations | Maintenance decision rule with a validation-based safety margin, risks of wrong predictions, recommendations, needs before deployment, optional streaming health monitor |
| 6. AI Use and Reflection | Tools used, what each produced, how it was verified, what was modified or rejected, reflection |

## Main findings

- On the official FD001 test set the LSTM and the Random Forest are equally accurate overall (RMSE about 13.9 and 13.6 cycles) and both beat Linear Regression (16.1).
- Close to failure (true RUL of at most 25 cycles) the LSTM is nearly twice as accurate as the Random Forest (MAE 2.0 against 3.6 cycles).
- With a 20-cycle lead time plus a safety margin set from validation errors, no test engine was alarmed late by any model, and the LSTM gave up the least useful life per removal (about 10 cycles, against 14 and 18).

## Repository layout

| Path | Content |
|---|---|
| [`notebook/`](notebook/) | **The final notebook (the graded deliverable)** |
| [`presentation/`](presentation/) | Slides (PowerPoint and PDF), the script that builds them, and the presentation guide |
| [`report/`](report/) | Written report (PDF, Word, LaTeX source and figures) and the earlier Assignment 2 report |
| [`dashboard/`](dashboard/) | Optional Streamlit dashboard built on the same models |
| [`docs/`](docs/) | Instructor guidelines, notebook plan and literature sources; also the static web dashboard served by GitHub Pages (`index.html`) |
| [`requirements.txt`](requirements.txt) | Python dependencies for a local run |
| [`AI_USE_LOG.md`](AI_USE_LOG.md) | Log of AI tool use by request: each task AI supported, what it returned, how it was checked, and what was changed or rejected (source for notebook Section 6) |

The slides, report and dashboard are companion material. The notebook is self-contained and does not depend on any of them.

## Dashboard

The optional Streamlit dashboard reuses the notebook's data, preprocessing and models. The fleet overview below shows the predicted RUL of the 100 test engines against the alarm threshold. More screenshots and the run instructions are in [`dashboard/`](dashboard/).

**Live version (no installation):** https://mohammedgalanazi.github.io/ISE518_G7/

The live page is a static replay hosted on GitHub Pages. The models were run once and their per-cycle predictions were exported, so the fleet overview, engine explorer, maintenance policy, live monitor and model comparison all work in the browser. Scoring your own data needs the Streamlit version.

![Dashboard fleet overview: predicted RUL per test engine with REMOVE, WATCH and OK status](dashboard/screenshots/fleet.png)

## Data citation

A. Saxena, K. Goebel, D. Simon, N. Eklund, "Damage propagation modeling for aircraft engine run-to-failure simulation," Proc. 1st Int. Conf. Prognostics and Health Management (PHM08), Denver, CO, 2008. doi:10.1109/PHM.2008.4711414
