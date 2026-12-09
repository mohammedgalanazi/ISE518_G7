# Notebook Plan: ISE518_G7_RUL_Prediction.ipynb

This plan follows the instructor guidelines (docs/project_guidelines.md) and stays consistent with the submitted Assignment 2 report (report/assignment2/A2-G7.tex). The six top-level headings are the six sections the guidelines require, in the required order. Every guideline step (1 to 11) is mapped to a subsection.

The notebook is the single final deliverable. It must run top to bottom with "Restart and Run All", load all data from public URLs, and be readable without the report.

## Notebook header (first Markdown cell)
- Title: Predictive Maintenance for Aircraft Engines: Remaining Useful Life Prediction from Multivariate Sensor Data
- ISE 518, KFUPM, Fall 2026, Group 7, all member names and IDs
- One-paragraph summary of the problem, models and main finding (fill in last)
- Short table of contents

## Setup cell
- Imports, random seeds (numpy, python, tensorflow), printed library versions.
- A `FAST_MODE` flag: True uses fewer epochs and a smaller experiment grid so the notebook runs quickly; False runs the full experiments.
- Global constants: `R_MAX = 125`, `WINDOW = 30`, data URLs.

## 1. Problem Description and Characterization
Guideline steps 1, 2 and 3. Reuse and adapt Assignment 2 text.
- 1.1 Problem and dataset selection (Step 1): RUL prediction for turbofan engines on NASA C-MAPSS, chosen from the course list.
- 1.2 Problem definition, scope and objectives (Step 2).
- 1.3 Importance, with sourced statistics: MRO and engine cost share, AOG cost, Southwest 1380 (same sources as the report).
- 1.4 Challenging aspects: latent health and weak labels, noisy redundant sensors, operating-condition masking, variability and truncation, asymmetric cost and small data.
- 1.5 Mathematical formulation (from the report): observation vector, exponential health model, capped RUL target, windowed learning problem, loss, metrics, maintenance rule. Use LaTeX in Markdown.
- 1.6 P-diagram: render as a Markdown table (signal, response, control, noise, error states) or draw with matplotlib. Do not rely on an external image file.
- 1.7 Dataset description: source category (public), URLs, structure (26 columns), subsets table, terms of use, citation.
- 1.8 Literature review (Step 3): one paragraph per paper and a summary table with columns Paper, Technique, Pros, Cons, Gap. Use the five papers in docs/literature_review.md. End with "Gaps addressed by this project".

## 2. Data Exploration and Preparation
- 2.1 Load data from URLs:
  - Course CSV (FD001 train with RUL): https://raw.githubusercontent.com/Dr-AlaaKhamis/ISE518/main/datasets/nasa_rul.csv
  - NASA archive for the official test set and RUL labels: https://data.nasa.gov/docs/legacy/CMAPSSData.zip, read in memory with urllib and zipfile (no manual download).
  - If the NASA URL fails, print a clear message and fall back to evaluating on held-out training engines.
- 2.2 Data quality: shape, dtypes, missing values, duplicates, value ranges, units per engine, consistency check that RUL equals max cycle minus cycle.
- 2.3 Exploration with plots:
  - Distribution of engine lifetimes (histogram).
  - Sensor trajectories against cycles for a few engines, and against RUL.
  - Standard deviation of each sensor, to identify constant ones.
  - Correlation of each sensor with RUL (heatmap or bar chart).
  - Operating settings (single regime in FD001).
- 2.4 Preprocessing:
  - Drop non-informative columns: setting_1, setting_2, setting_3, s_1, s_5, s_6, s_10, s_16, s_18, s_19. Justify with the exploration plots.
  - Capped target y = min(RUL, 125). Plot raw against capped RUL for one engine.
  - Split by engine: about 80% train and 20% validation engines (fixed seed). Never split by row.
  - Min-max scaling fit on training engines only, applied to validation and test.
- 2.5 Sequence windows for the LSTM: windows of length 30 over the 14 sensors; for the test set, use the last 30 cycles of each engine (FD001 test minimum history is 31 cycles).
- 2.6 Feature engineering for baselines: per window, the last value, mean, standard deviation and linear slope of each sensor, giving a flat table for Linear Regression and Random Forest.

## 3. Analytics and Modeling
Guideline steps 4, 5, 6, 8 and 9.
- 3.1 Primary approach and justification (Step 4): LSTM, because degradation is a temporal process; supported by the literature review (Asif et al. 2022, Chen et al. 2021); simpler and cheaper than Transformer models (Mo et al. 2021).
- 3.2 Evaluation metrics (Step 5):
  - Quantitative: MAE, RMSE, R^2, PHM08 score (asymmetric, from the report), training time, inference time.
  - Qualitative: interpretability, scalability, ease of integration with observability tools, implementation complexity.
  - Write metric functions once and reuse them for every model.
- 3.3 LSTM implementation (Step 6): TensorFlow/Keras; baseline configuration (for example 1 layer, 64 units, dropout 0.2, Adam, MSE loss, early stopping on validation loss). Plot training and validation loss curves.
- 3.4 Experimental analysis (Step 9): vary one factor at a time from the baseline configuration:
  - Number of LSTM layers: 1 against 2.
  - Learning rate: 1e-2, 1e-3, 1e-4.
  - Window length: 20, 30 (and 40 only if test histories allow; otherwise pad and say so).
  - Optional: units (32, 64, 128) and RUL cap (100, 125, 150).
  - Record validation RMSE, MAE, PHM08 score and training time for every run in a results table; plot RMSE against each factor. Select the final configuration on validation results only, never on the test set.
- 3.5 Comparative approaches (Step 8): Linear Regression and Random Forest on the engineered window features, trained on the same engines with the same target. Show Random Forest feature importances.

## 4. Evaluation and Results
Guideline steps 5 (example), 9 and 10.
- 4.1 Final test results on the official FD001 test set for LSTM, Random Forest and Linear Regression: a table with MAE, RMSE, R^2, PHM08 score, training time and inference time.
- 4.2 Predicted against actual RUL scatter plot for each model, with the diagonal line.
- 4.3 Error analysis: histogram of errors (predicted minus true); share of late predictions; errors by true-RUL range (for example 0 to 25, 25 to 50, 50 to 125, above 125).
- 4.4 RUL trajectories for a few test engines (predicted against true over cycles).
- 4.5 Poor-performance cases: list the worst engines, plot their sensors and discuss why (short histories, unusual degradation, cap effect).
- 4.6 Interpretability: permutation importance for the LSTM (or SHAP, optional) compared with Random Forest importances.
- 4.7 Qualitative comparison table: interpretability, complexity, scalability, observability integration.
- 4.8 Pros and cons of the LSTM and comparison with the literature: compare against the reviewed papers qualitatively, and quote their numbers only if verified in the full papers and measured the same way (same subset, same cap, last-cycle test evaluation).
- 4.9 Limitations and assumptions: simulated data, single regime (FD001), capped label, small number of engines, no uncertainty estimate.

## 5. Engineering Interpretation and Recommendations
Guideline steps 10 and 11 (engineering part). Link back to the P-F interval and the maintenance rule in the report.
- 5.1 Maintenance decision rule: schedule removal when predicted RUL <= tau. Choose an illustrative tau (for example 20 to 30 cycles of planning lead time) and add a safety margin based on observed errors (following de Pater et al. 2022). On the test engines, count timely removals, late (missed) cases and the average number of cycles given up by removing early.
- 5.2 Risks of incorrect predictions: late predictions risk in-service failure (safety); early predictions waste life and add cost; explain why the PHM08 score is used.
- 5.3 Practical recommendations: which model to deploy and why; how to set the threshold; retraining and monitoring needs.
- 5.4 What is needed before real-world deployment: real fleet data, multiple regimes (FD002 to FD004 with regime-wise normalization), uncertainty quantification, sensor drift and missing data handling, integration with maintenance planning systems.
- 5.5 Discussion and contribution (Step 10): summarize findings, compare with the literature and the baselines, state which gaps from 1.8 were addressed, and list extensions (edge deployment, real-time monitoring).
- 5.6 Optional extension (Step 7 and example Step 8): simulate streaming sensor readings for one test engine cycle by cycle, update the predicted RUL as a health indicator, and plot it as a simple dashboard with an alert when it crosses tau. Mention how OpenTelemetry and Grafana would carry this in production. Mark this subsection as optional.

## 6. AI Use and Reflection
Guideline step 11 (AI part) and example Step 7.
- Built from the team's dated log of AI tool use. For each significant AI contribution: what the tool produced, how the team verified it, and what was modified or rejected. Examples of verification: recomputing statistics, checking citations against the publisher or Crossref, running code and inspecting outputs, comparing with lecture material.
- Be specific and honest. Do not just state that AI was used.

## Final checklist before submission
- [ ] Kernel restarted and the whole notebook runs top to bottom without errors.
- [ ] Data loads only from URLs; no local paths.
- [ ] Every code cell has comments; every major step has a Markdown cell explaining the choice.
- [ ] All six required sections present, in order, with the guideline steps covered.
- [ ] Literature table with 3 to 5 papers from 2020 to 2025 and full citations.
- [ ] Metrics table (quantitative and qualitative) for LSTM against at least one baseline.
- [ ] Experimental analysis with at least layers and learning rate varied.
- [ ] Predicted against actual RUL plot and poor-case analysis.
- [ ] Engineering recommendations tied to the maintenance threshold.
- [ ] AI use and reflection section completed from the log.
- [ ] No em-dashes anywhere in the notebook text.
- [ ] Group member names and IDs in the header.
