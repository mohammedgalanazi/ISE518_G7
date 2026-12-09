# AI Use Log

This log is the source for notebook Section 6 (AI Use and Reflection). It is organized by request: each entry states the specific task the team asked an AI tool to do, what the tool returned, how that output was checked, and what was changed or rejected. The guidelines ask for exactly this, not a general statement that AI was used.

Tools: Claude (claude.ai chat) and Claude Code (an AI coding agent working in the project folder).

How to read the "Type" column:
- **Draft**: the AI wrote a first version of text or code for a task the team specified.
- **Check**: the AI was asked to verify, test or review existing work.
- **Format**: the AI converted or packaged existing content without changing results.

## Summary of requests

| No. | Date | Request | Type | Outcome after checking |
|---|---|---|---|---|
| 1 | 2026-09-26 | Assignment 2 report from the team's proposal | Draft | Dataset counts recomputed from the NASA files; text trimmed to 2 pages |
| 2 | 2026-10-09 | Map the guidelines to a notebook plan; find 2020 to 2025 papers | Draft, Check | Five papers checked against Crossref; one 2017 paper flagged as outside the window |
| 3 | 2026-10-09 | Repository setup and notebook Sections 1 and 2 | Draft | Two AI statements about sensors corrected after reading the outputs |
| 4 | 2026-10-09 | Notebook Section 3: metrics, LSTM, experiments, baselines | Draft | First LSTM version rejected (did not converge); target scaling added |
| 5 | 2026-10-09 | Notebook Section 4: test evaluation and error analysis | Draft, Check | Two overstated sentences corrected; unexpected result reported as found |
| 6 | 2026-10-10 | Notebook Section 5: maintenance rule and recommendations | Draft, Check | Consistency check exposed a float32 bug; fixed and all numbers re-checked |
| 7 | 2026-10-10 | Notebook Section 6 draft and header summary | Draft | Team verification left empty for the team to write |
| 8 | 2026-10-10 | Companion dashboard, report and slides | Draft, Format | Dashboard reproduces the notebook numbers; one unverified statistic left out |
| 9 | 2026-11-12 | Assignment 3 EDA notebook (separate deliverable) | Draft | Several wrong values in the first draft corrected against the outputs |
| 10 | 2026-11-28 | Review against the submission requirements and rubric; packaging | Check, Format | Clean-folder rerun passed; Markdown only, no code changed |
| 11 | 2026-12-04 | Shorten the presentation to 8 to 10 minutes; speaker notes; study guide | Draft, Format | No new numbers; script trimmed from about 10 to about 9 minutes |
| 12 | 2026-12-04 | PDF copies and an animated slide deck | Format | Same content and numbers as the PowerPoint deck |
| 13 | 2026-12-09 | Static web version of the dashboard for GitHub Pages | Draft, Check | RF and LR match the notebook; LSTM differs slightly and the page says so |

## Entries

### 1. Assignment 2 report (2026-09-26, Claude chat)
- **Request:** draft the 2-page LaTeX report (problem characterization, formulation and P-diagram, dataset) from the team's proposal.
- **AI output:** the LaTeX source and PDF, the mathematical formulation, the P-diagram and the dataset table.
- **How it was checked:** dataset counts and lifetimes were computed by downloading the official NASA archive and the course CSV, not copied from secondary sources. This revealed that the NASA readme swaps the FD004 train and test engine counts (the files contain 249 and 248). The PHM08 score formula was taken from the Saxena et al. (2008) paper inside the NASA archive.
- **Changed or rejected:** wording was trimmed to fit 2 pages; one market statistic and one reference were dropped for space.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 2. Notebook plan and literature search (2026-10-09, Claude chat)
- **Request:** map the instructor guidelines onto a notebook plan consistent with the submitted report, and find 2020 to 2025 literature.
- **AI output:** `docs/notebook_plan.md` and `docs/literature_review.md` (five papers).
- **How it was checked:** authors, titles, venues, volumes, pages and DOIs of all five papers were checked against Crossref metadata; method summaries came from abstracts and publisher pages.
- **Changed or rejected:** the 2017 LSTM paper used in the report was flagged as outside the required 2020 to 2025 window and kept only as background. No result values from the papers were accepted without a check in the paper itself.

### 3. Repository setup and notebook Sections 1 and 2 (2026-10-09, Claude Code)
- **Request:** set up Git and a GitHub repository, write the README, and write notebook Section 1 (problem characterization, formulation, P-diagram, dataset, literature review) and Section 2 (data loading, quality checks, exploration, preprocessing, windowing, baseline features).
- **AI output:** `.gitignore`, `README.md`, the notebook header, the setup cell and Sections 1 and 2.
- **How it was checked:** both data URLs were downloaded and their contents listed before the loaders were written. Section 1 reuses the wording, statistics and references of the submitted Assignment 2 report and the Crossref-checked literature entries. Each section was executed top to bottom, and the printed data checks (row counts, engine lifetimes, RUL consistency, test history lengths) were compared with the values recorded in the project notes. Sensor names and units were checked against Table 2 of Saxena et al. (2008).
- **Changed or rejected:**
  1. The coefficient of variation was dropped as the criterion for constant sensors, because the informative fan speeds s_8 and s_13 also have a tiny coefficient of variation. The number of distinct values is used instead.
  2. The first draft said all speed sensors rise toward failure. The sensor plots show the core speeds s_9 and s_14 rise in some engines and fall in others (correlation with RUL only about -0.39 and -0.31), so the text was corrected.
  3. No RMSE or score values from the reviewed papers were quoted, and the literature table's "Gap" column was reworded as "Opportunity for this project" so it does not claim weaknesses that were not checked in the full texts.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 4. Notebook Section 3, modeling and experiments (2026-10-09, Claude Code)
- **Request:** implement the metric functions, the LSTM, the one-factor-at-a-time experiments (layers, learning rate, window length; units in full mode) and the Linear Regression and Random Forest baselines.
- **AI output:** Section 3 code and Markdown.
- **How it was checked:** the PHM08 score function was tested on hand-computed values (an error of -13 and of +10 both give e - 1, and late errors cost more than early ones of the same size). The notebook was executed top to bottom and the results were reproduced in three separate runs (identical to one decimal place). The test set is not used anywhere in Section 3.
- **Changed or rejected:** the first LSTM version, trained on the raw target in cycles, was rejected after its outputs were inspected. Every run used all 40 epochs, two configurations collapsed to a constant prediction (R^2 about 0), and the baseline LSTM (validation RMSE about 23) was worse than Linear Regression (about 17.6). A separate probe showed that scaling the target to y / R_MAX, with more epochs and early stopping, fixed convergence (baseline RMSE about 13.8). The change and its reason are documented in Section 3.3. The experimental findings were written only after the run, from the printed results.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 5. Notebook Section 4, evaluation and results (2026-10-09, Claude Code)
- **Request:** final test evaluation of the three models, error analysis by RUL range, test trajectories, worst-case analysis, permutation importance, qualitative comparison, pros and cons, limitations.
- **AI output:** Section 4 code and Markdown, plus a seed-robustness check (retraining the LSTM and Random Forest with two extra seeds) added because the two models were within one cycle on validation.
- **How it was checked:** the code was executed first, and the discussion was written afterwards from the printed tables and figures, which were inspected one by one. Every number quoted in the text was compared with the outputs. The notebook was then re-executed and reproduced the same test results.
- **Changed or rejected:** two draft sentences were corrected for overstating the data (the mid-life bias range, and how far the worst engines' sensor levels sit from the fleet). The result that the Random Forest slightly beats the LSTM on test RMSE and PHM08 score, reversing the validation ranking, is reported as found; the text does not claim the LSTM is better overall. No numbers from the reviewed papers were compared with ours, because their protocols differ.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 6. Notebook Section 5, engineering interpretation (2026-10-10, Claude Code)
- **Request:** simulate the maintenance threshold rule on the test engines, set safety margins, and write the risks, recommendations, deployment needs, discussion and the optional streaming extension.
- **AI output:** Section 5 code and Markdown. The safety margin of each model is set from its validation errors near failure (95th percentile), so the test set is never used to choose it.
- **How it was checked:** a built-in consistency check asserts that the per-cycle predictions at each engine's last cycle equal the Section 4 test predictions.
- **Changed or rejected:**
  1. The consistency check failed for the Random Forest at first. The window features, computed in float32 with a batched einsum, differed by about 1e-7 depending on batch size, which flipped some tree splits (up to 0.16 cycles). The feature function in Section 2 was changed to float64 with per-window sums, the whole notebook was re-run, and every number quoted in Sections 3 and 4 was re-checked and updated where it changed (Random Forest seed mean 13.53 to 13.54, one bias value 4.6 to 4.7).
  2. Timing statements were rewritten as ranges, because training time varies between runs.
  3. Draft wording "twice as accurate" near failure was changed to "nearly twice" (MAE 2.0 against 3.6), and the smoothing gain was corrected from "1 to 2" to "about 1 to 2.5" cycles, to match the printed tables.
  4. The sweep figure showed that at the same margin the LSTM does not give up less life than the Random Forest. The text attributes the LSTM's advantage to the smaller margin it needs, not to the rule itself.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 7. Notebook Section 6 draft and header summary (2026-10-10, Claude Code)
- **Request:** draft Section 6 (AI Use and Reflection) from this log, and write the header summary of the main findings.
- **AI output:** a table of significant AI contributions with verification and changes, a reflection, and an empty "Team verification" subsection.
- **How it was checked:** every row of the Section 6 table corresponds to an entry in this log. The header numbers were compared with the final executed outputs. The complete notebook was executed from a fresh kernel with no errors.
- **Changed or rejected:** the AI did not fill in what each member personally verified. That part was left for the team and completed on 2026-11-28 (entry 10).

### 8. Companion dashboard, report and slides (2026-10-10, Claude Code)
- **Request:** build an interactive web dashboard on the notebook models, a written report (LaTeX, PDF and Word) and a presentation. These are companion material; the notebook is the graded deliverable.
- **AI output:** `dashboard/` (Streamlit app and pipeline module), `report/` (LaTeX source, PDF, Word version, figures exported from the notebook, dashboard screenshots) and `presentation/` (PowerPoint with speaker notes, generated by a script).
- **How it was checked:** the dashboard re-implements the notebook pipeline and reproduces its test results exactly (RMSE 13.86, 13.58, 16.13; margins 12.4, 18.3, 33.0; 9.9 cycles given up). Every tab was exercised with Streamlit's headless test runner with no exceptions. Every number in the report and slides was copied from the executed notebook outputs. The rendered PDF, Word file and slides were inspected page by page.
- **Changed or rejected:** a control character in Section 3.3 (an escape sequence that corrupted "$\approx$") was found while preparing the report and fixed. The de Pater et al. 7.4% failure-cost figure was confirmed against the paper's abstract and is quoted in Section 1.8. A second figure ("about 24%") is not in the abstract and the full text could not be accessed, so it is not quoted anywhere.

### 9. Assignment 3 EDA notebook (2026-11-12, Claude Code)
- **Request:** build the Assignment 3 exploratory data analysis notebook on the project dataset, following the assignment instructions. It is a separate course deliverable and not part of this repository.
- **AI output:** the notebook (loading, cleaning, z-score outliers, univariate analysis, correlation and significance tests, OLS regression, time-series summaries, seasonal decomposition, two dashboard figures) and the Markdown findings after each step.
- **How it was checked:** the notebook was executed top to bottom with no errors, and every number in the Markdown findings was compared against the printed outputs.
- **Changed or rejected:** the first draft had wrong values (stage-to-stage T50 shift, mean life per group, multiple-regression R^2 and RMSE, ADF result on the differenced series) and an overstated Weibull fit (KS p = 0.013). These were corrected before delivery. The assignment's generic variables were mapped to C-MAPSS equivalents, and categorical variables were derived (health stage, life group) because FD001 has none.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 10. Review against the requirements and submission packaging (2026-11-28, Claude Code)
- **Request:** check the project against the submission requirements and the assessment rubric, and prepare the single-URL submission (public repository, notebook openable in Google Colab, setup instructions, updated slides).
- **AI output:** the repository layout and README (Colab link, setup, rubric map), a Colab badge and run instructions in the notebook header, a new Section 6.1 row, an updated presentation and a presentation guide with likely questions.
- **How it was checked:** the notebook was re-executed from a fresh kernel in an empty folder (no local files, data from the two public URLs only): 52 of 52 code cells ran with no errors, and the test metrics of that run were compared with the values quoted in the notebook text. The rendered slides were inspected one by one and two overlapping layouts were fixed.
- **Changed or rejected:** only Markdown cells and notebook metadata were edited (no code). The unused third-member placeholder row was removed from the header.
- **Team verification:** the team confirmed on 2026-11-28 that both members had checked the whole notebook. At the team's request the AI worded that confirmation as notebook Section 6.4 and the "Team verification" lines in this log. The statement reflects the team's own confirmation, not a check made by the AI.
- **Limit of the AI checks:** a planned second run with older library versions was abandoned because the package download stalled, so the notebook was only tested with the library versions printed in its setup cell. The AI could not run the notebook inside Google Colab itself.

### 11. Presentation for an 8 to 10 minute slot, speaker notes and study guide (2026-12-04, Claude Code)
- **Request:** resize the presentation to an 8 to 10 minute slot with speaker notes, and write a study guide that explains the technical aspects and gives the full words of every abbreviation.
- **AI output:** a rewritten `presentation/make_slides.py` (12 main slides, a questions slide and backup slides, each with a spoken script), the rebuilt PowerPoint file, speaker notes with a time estimate per slide, and a project overview document.
- **How it was checked:** no new analysis was run and no new numbers were introduced. Every figure in the slides and the script was taken from the executed notebook outputs. Sensor names and units were copied from the notebook's sensor table. The deck was rendered to PDF and every slide inspected for layout.
- **Changed or rejected:** the earlier deck was too long for the slot, so the P-diagram, the full limitations list and the qualitative comparison moved to backup slides. A first script of 1,245 words (about 10 minutes) was trimmed to 1,155 words (about 9 minutes at 125 words per minute; an estimate from the word count, not a timed rehearsal). The expansion of "FD" in FD001 is not given in the NASA readme, so none was invented.

### 12. PDF copies and an animated slide deck (2026-12-04, Claude Code)
- **Request:** provide PDF versions of the presentation material and an animated version of the slides for presenting.
- **AI output:** PDF copies converted from the existing files (no content change) and an animated web deck with the same main slides and speaker notes.
- **How it was checked:** the animated deck reuses the numbers and the script of the PowerPoint deck. Its layout was previewed slide by slide. The preview could not show the figures or play the animations, so those need a check in Present mode by the team.

### 13. Static dashboard for GitHub Pages (2026-12-09, Claude Code)
- **Request:** publish the dashboard as a GitHub Pages site, improve its visual design, and add a button that links to the repository.
- **AI output:** `dashboard/export_static.py` (runs the models once and exports per-cycle predictions for the 100 test engines), `docs/index.html` (a static page that recomputes the metrics, charts and maintenance policy in the browser) and the dashboard screenshots in the README.
- **How it was checked:** every tab was opened in a headless browser at desktop, dark-mode and phone sizes with no errors. The policy table computed in the browser was compared with the notebook: Random Forest (margin 18.3, 14.0 cycles given up) and Linear Regression (33.0, 18.1) are identical.
- **Changed or rejected:** the LSTM retrained on the export machine does not reproduce the notebook exactly (test RMSE 14.09 against 13.86; margin 14.7 against 12.4). This was not hidden or adjusted: the page states the difference on its About tab, and the notebook remains the reference. The "Score your own data" tab was left out of the static page because it needs a running model.

## What the AI did not do
- It did not write the team verification statements on its own. Notebook Section 6.4 records what the two team members confirmed they checked.
- It did not choose results. Where the outcome was unexpected (the Random Forest matching or beating the LSTM on overall test error), the notebook reports it as found.
- It did not quote results from the reviewed papers that were not confirmed in the papers themselves.
