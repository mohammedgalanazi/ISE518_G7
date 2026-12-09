# Engine RUL Dashboard (ISE 518, Group 7)

An interactive web dashboard built on the models of the course notebook
(`notebook/ISE518_G7_RUL_Prediction.ipynb`). It uses the same data URLs, preprocessing, seed and model
settings, so its test results match the notebook (LSTM RMSE 13.86, Random Forest 13.58, Linear
Regression 16.13 on the official FD001 test set).

![Fleet overview tab: predicted RUL per test engine with REMOVE, WATCH and OK status](screenshots/fleet.png)

## Run

From the repository root, after `pip install -r requirements.txt`:

```bash
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

Then open http://localhost:8501. On the first start the app downloads the data from the public URLs and
trains the three models (about one minute on CPU); they are saved in `dashboard/artifacts/` and reused.
To retrain from the command line: `python dashboard/pipeline.py`.

## Tabs

| Tab | What it shows |
|---|---|
| Fleet overview | Predicted RUL of all 100 test engines with REMOVE / WATCH / OK status against the alarm threshold |
| Engine explorer | Predicted against true RUL over the life of one engine, and its raw sensor readings |
| Maintenance policy | Outcomes of the rule "remove when predicted RUL <= tau + m" (timely, late, missed), life given up, and the margin trade-off curve |
| Live monitor | Cycle-by-cycle streaming simulation with a health indicator, an alert and OpenTelemetry-style records |
| Model comparison | Test metrics (MAE, RMSE, R², PHM08, late share), predicted against true scatter, error by RUL range |
| Score your own data | Upload a C-MAPSS style history (NASA text or CSV) and get predictions for every cycle, downloadable as CSV |
| About | Model settings, safety margins, data sources, retrain button |

The sidebar sets the decision model, the lead time tau, the safety margin (from validation errors or
manual) and the optional 3-cycle moving median; every tab updates with these settings.

## Screenshots

Taken from the running app (LSTM as the decision model, lead time of 20 cycles, validation-based safety margin).

| Tab | Screenshot |
|---|---|
| Fleet overview | ![Fleet overview](screenshots/fleet.png) |
| Engine explorer | ![Engine explorer](screenshots/engine.png) |
| Maintenance policy | ![Maintenance policy](screenshots/maintenance.png) |
| Live monitor | ![Live monitor](screenshots/live.png) |
| Model comparison | ![Model comparison](screenshots/model.png) |

## Static web version (GitHub Pages)

A static copy of the dashboard is served from the `docs/` folder at
https://mohammedgalanazi.github.io/ISE518_G7/ and needs no installation.

GitHub Pages serves files only and cannot run Python, so the models are not executed in the browser.
`export_static.py` runs the trained models once and writes the per-cycle predictions of the 100 test
engines to `docs/dashboard_data.js`. The page (`docs/index.html`) then recomputes every table, chart and
policy outcome in the browser from those predictions, so the sliders stay interactive. The "Score your
own data" tab is not included, because it needs a running model.

To refresh the exported data after retraining:

```bash
python dashboard/export_static.py
```

Note on reproducibility: the Random Forest and Linear Regression results on the page equal the notebook
exactly. The exported LSTM was trained on a different machine and TensorFlow build, and its results
differ slightly (test RMSE 14.09 against 13.86 in the notebook, validation margin 14.7 against 12.4).
The page states this on its About tab. Run the export on the machine that produced the notebook results
to make the two agree.

To switch the site on (once): repository Settings, Pages, Source "Deploy from a branch", branch `main`,
folder `/docs`, Save.

## Files
- `screenshots/`: the images shown above.

- `pipeline.py`: data loading, preprocessing, training, prediction and the maintenance-policy simulation.
- `app.py`: the Streamlit interface.
- `export_static.py`: exports the predictions used by the static web version in `docs/`.
