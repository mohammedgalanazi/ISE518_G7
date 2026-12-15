# AI Use Log

This log is the source for notebook Section 6 (AI Use and Reflection). It is organized by request: each entry states the specific task the team asked an AI tool to support, what the tool returned, how that output was checked, and what was changed or rejected. The guidelines ask for exactly this, not a general statement that AI was used.

Tools: Claude (claude.ai chat) and Claude Code (an AI coding assistant working in the project folder). In every entry the team member did the task; the AI tool provided support (a first draft, a check, or a formatting pass) that the team reviewed, verified against the data and outputs, and edited or rejected as needed.

How to read the "Type" column:
- **Draft**: the AI wrote a first version of text or code as a starting point for a task the team specified.
- **Check**: the AI was asked to verify, test or review existing work.
- **Format**: the AI converted or packaged existing content without changing results.

## Summary of requests

| No. | Date | Request | Type | Outcome after checking |
|---|---|---|---|---|
| 1 | 2026-09-26 | Support for Assignment 2 report from the team's proposal | Draft | Dataset counts recomputed from the NASA files; text trimmed to 2 pages |
| 2 | 2026-10-09 | Support for mapping the guidelines to a notebook plan; finding 2020 to 2025 papers | Draft, Check | Five papers checked against Crossref; one 2017 paper flagged as outside the window |
| 3 | 2026-10-09 | Support for repository setup and notebook Sections 1 and 2 | Draft | Two AI statements about sensors corrected after reading the outputs |
| 4 | 2026-10-09 | Support for notebook Section 3: metrics, LSTM, experiments, baselines | Draft | First LSTM version rejected (did not converge); target scaling added |
| 5 | 2026-10-09 | Support for notebook Section 4: test evaluation and error analysis | Draft, Check | Two overstated sentences corrected; unexpected result reported as found |
| 6 | 2026-10-10 | Support for notebook Section 5: maintenance rule and recommendations | Draft, Check | Consistency check exposed a float32 bug; fixed and all numbers re-checked |
| 7 | 2026-10-10 | Support for notebook Section 6 draft and header summary | Draft | Team verification left empty for the team to write |
| 8 | 2026-10-10 | Support for companion dashboard, report and slides | Draft, Format | Dashboard reproduces the notebook numbers; one unverified statistic left out |
| 9 | 2026-11-12 | Support for Assignment 3 EDA notebook (separate deliverable) | Draft | Several wrong values in the first draft corrected against the outputs |
| 10 | 2026-11-28 | Support for review against the submission requirements and rubric; packaging | Check, Format | Clean-folder rerun passed; Markdown only, no code changed |
| 11 | 2026-12-04 | Support for shortening the presentation to 8 to 10 minutes; speaker notes; study guide | Draft, Format | No new numbers; script trimmed from about 10 to about 9 minutes |
| 12 | 2026-12-04 | Support for PDF copies and an animated slide deck | Format | Same content and numbers as the PowerPoint deck |
| 13 | 2026-12-09 | Support for static web version of the dashboard for GitHub Pages | Draft, Check | RF and LR match the notebook; LSTM differs slightly and the page says so |

## Entries

### 1. Assignment 2 report (2026-09-26, Claude chat, support)
- **Task:** I drafted the 2-page LaTeX report (problem characterization, formulation and P-diagram, dataset) from the team's proposal, with Claude helping produce the first LaTeX source and PDF.
- **AI output:** the LaTeX source and PDF, the mathematical formulation, the P-diagram and the dataset table.
- **How it was checked:** I computed the dataset counts and lifetimes by downloading the official NASA archive and the course CSV, not from secondary sources. This revealed that the NASA readme swaps the FD004 train and test engine counts (the files contain 249 and 248). I took the PHM08 score formula from the Saxena et al. (2008) paper inside the NASA archive.
- **Changed or rejected:** I trimmed the wording to fit 2 pages and dropped one market statistic and one reference for space.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 2. Notebook plan and literature search (2026-10-09, Claude chat, support)
- **Task:** I mapped the instructor guidelines onto a notebook plan consistent with the submitted report and found 2020 to 2025 literature, with Claude supporting the mapping and search.
- **AI output:** `docs/notebook_plan.md` and `docs/literature_review.md` (five papers).
- **How it was checked:** I checked the authors, titles, venues, volumes, pages and DOIs of all five papers against Crossref metadata; the method summaries came from abstracts and publisher pages.
- **Changed or rejected:** the 2017 LSTM paper used in the report was flagged as outside the required 2020 to 2025 window and kept only as background. I accepted no result values from the papers without checking them in the paper itself.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 3. Repository setup and notebook Sections 1 and 2 (2026-10-09, Claude Code, support)
- **Task:** I set up Git and the GitHub repository, wrote the README, and wrote notebook Section 1 (problem characterization, formulation, P-diagram, dataset, literature review) and Section 2 (data loading, quality checks, exploration, preprocessing, windowing, baseline features), using Claude to help produce the first versions.
- **AI output:** a first version of `.gitignore`, `README.md`, the notebook header, the setup cell and Sections 1 and 2.
- **How it was checked:** I downloaded both data URLs and listed their contents before writing the loaders. Section 1 reuses the wording, statistics and references of the submitted Assignment 2 report and the Crossref-checked literature entries. I executed each section top to bottom and compared the printed data checks (row counts, engine lifetimes, RUL consistency, test history lengths) with the values in my project notes. I checked sensor names and units against Table 2 of Saxena et al. (2008).
- **Changed or rejected:**
  1. I dropped the coefficient of variation as the criterion for constant sensors, because the informative fan speeds s_8 and s_13 also have a tiny coefficient of variation. I used the number of distinct values instead.
  2. The first draft said all speed sensors rise toward failure. The sensor plots show the core speeds s_9 and s_14 rise in some engines and fall in others (correlation with RUL only about -0.39 and -0.31), so I corrected the text.
  3. I did not quote any RMSE or score values from the reviewed papers, and I reworded the literature table's "Gap" column as "Opportunity for this project" so it does not claim weaknesses that were not checked in the full texts.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 4. Notebook Section 3, modeling and experiments (2026-10-09, Claude Code, support)
- **Task:** I implemented the metric functions, the LSTM, the one-factor-at-a-time experiments (layers, learning rate, window length; units in full mode) and the Linear Regression and Random Forest baselines, with Claude supporting the first implementation.
- **AI output:** a first version of the Section 3 code and Markdown.
- **How it was checked:** I tested the PHM08 score function on hand-computed values (an error of -13 and of +10 both give e - 1, and late errors cost more than early ones of the same size). I executed the notebook top to bottom and reproduced the results in three separate runs (identical to one decimal place). The test set is not used anywhere in Section 3.
- **Changed or rejected:** I rejected the first LSTM version, trained on the raw target in cycles, after inspecting its outputs. Every run used all 40 epochs, two configurations collapsed to a constant prediction (R^2 about 0), and the baseline LSTM (validation RMSE about 23) was worse than Linear Regression (about 17.6). A separate probe showed that scaling the target to y / R_MAX, with more epochs and early stopping, fixed convergence (baseline RMSE about 13.8). I documented the change and its reason in Section 3.3. I wrote the experimental findings only after the run, from the printed results.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 5. Notebook Section 4, evaluation and results (2026-10-09, Claude Code, support)
- **Task:** I ran the final test evaluation of the three models and the error analysis (by RUL range, test trajectories, worst-case analysis, permutation importance, qualitative comparison, pros and cons, limitations), with Claude supporting the code and Markdown. I also added a seed-robustness check (retraining the LSTM and Random Forest with two extra seeds) because the two models were within one cycle on validation.
- **AI output:** a first version of the Section 4 code and Markdown.
- **How it was checked:** I executed the code first and wrote the discussion afterwards from the printed tables and figures, which I inspected one by one. I compared every number quoted in the text with the outputs, then re-executed the notebook and reproduced the same test results.
- **Changed or rejected:** I corrected two draft sentences that overstated the data (the mid-life bias range, and how far the worst engines' sensor levels sit from the fleet). I report the result that the Random Forest slightly beats the LSTM on test RMSE and PHM08 score, reversing the validation ranking, as found; the text does not claim the LSTM is better overall. I did not compare numbers from the reviewed papers with ours, because their protocols differ.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 6. Notebook Section 5, engineering interpretation (2026-10-10, Claude Code, support)
- **Task:** I simulated the maintenance threshold rule on the test engines, set safety margins, and wrote the risks, recommendations, deployment needs, discussion and the optional streaming extension, with Claude supporting the code and Markdown. I set the safety margin of each model from its validation errors near failure (95th percentile), so the test set is never used to choose it.
- **AI output:** a first version of the Section 5 code and Markdown.
- **How it was checked:** I added a built-in consistency check that asserts the per-cycle predictions at each engine's last cycle equal the Section 4 test predictions.
- **Changed or rejected:**
  1. The consistency check failed for the Random Forest at first. The window features, computed in float32 with a batched einsum, differed by about 1e-7 depending on batch size, which flipped some tree splits (up to 0.16 cycles). I changed the feature function in Section 2 to float64 with per-window sums, re-ran the whole notebook, and re-checked every number quoted in Sections 3 and 4, updating where it changed (Random Forest seed mean 13.53 to 13.54, one bias value 4.6 to 4.7).
  2. I rewrote the timing statements as ranges, because training time varies between runs.
  3. I changed the draft wording "twice as accurate" near failure to "nearly twice" (MAE 2.0 against 3.6), and corrected the smoothing gain from "1 to 2" to "about 1 to 2.5" cycles, to match the printed tables.
  4. The sweep figure showed that at the same margin the LSTM does not give up less life than the Random Forest. I attribute the LSTM's advantage to the smaller margin it needs, not to the rule itself.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 7. Notebook Section 6 draft and header summary (2026-10-10, Claude Code, support)
- **Task:** I drafted Section 6 (AI Use and Reflection) from this log and wrote the header summary of the main findings, with Claude supporting the draft.
- **AI output:** a table of significant AI contributions with verification and changes, a reflection, and an empty "Team verification" subsection.
- **How it was checked:** every row of the Section 6 table corresponds to an entry in this log. I compared the header numbers with the final executed outputs. I executed the complete notebook from a fresh kernel with no errors.
- **Changed or rejected:** the AI did not fill in what each member personally verified. I left that part for the team and completed it on 2026-11-28 (entry 10).
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 8. Companion dashboard, report and slides (2026-10-10, Claude Code, support)
- **Task:** I built an interactive web dashboard on the notebook models, a written report (LaTeX, PDF and Word) and a presentation, with Claude supporting the build. These are companion material; the notebook is the graded deliverable.
- **AI output:** a first version of `dashboard/` (Streamlit app and pipeline module), `report/` (LaTeX source, PDF, Word version, figures exported from the notebook, dashboard screenshots) and `presentation/` (PowerPoint with speaker notes, generated by a script).
- **How it was checked:** the dashboard re-implements the notebook pipeline and reproduces its test results exactly (RMSE 13.86, 13.58, 16.13; margins 12.4, 18.3, 33.0; 9.9 cycles given up). I exercised every tab with Streamlit's headless test runner with no exceptions. I copied every number in the report and slides from the executed notebook outputs, and inspected the rendered PDF, Word file and slides page by page.
- **Changed or rejected:** I found and fixed a control character in Section 3.3 (an escape sequence that corrupted "$\approx$") while preparing the report. I confirmed the de Pater et al. 7.4% failure-cost figure against the paper's abstract and quote it in Section 1.8. A second figure ("about 24%") is not in the abstract and I could not access the full text, so I do not quote it anywhere.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 9. Assignment 3 EDA notebook (2026-11-12, Claude Code, support)
- **Task:** I built the Assignment 3 exploratory data analysis notebook on the project dataset, following the assignment instructions, with Claude supporting the first version. It is a separate course deliverable and not part of this repository.
- **AI output:** a first version of the notebook (loading, cleaning, z-score outliers, univariate analysis, correlation and significance tests, OLS regression, time-series summaries, seasonal decomposition, two dashboard figures) and the Markdown findings after each step.
- **How it was checked:** I executed the notebook top to bottom with no errors and compared every number in the Markdown findings against the printed outputs.
- **Changed or rejected:** the first draft had wrong values (stage-to-stage T50 shift, mean life per group, multiple-regression R^2 and RMSE, ADF result on the differenced series) and an overstated Weibull fit (KS p = 0.013). I corrected these before delivery. I mapped the assignment's generic variables to C-MAPSS equivalents and derived categorical variables (health stage, life group) because FD001 has none.
- **Team verification:** reviewed by both team members before submission (see notebook Section 6.4).

### 10. Review against the requirements and submission packaging (2026-11-28, Claude Code, support)
- **Task:** I checked the project against the submission requirements and the assessment rubric and prepared the single-URL submission (public repository, notebook openable in Google Colab, setup instructions, updated slides), with Claude supporting the review and packaging.
- **AI output:** a first version of the repository layout and README (Colab link, setup, rubric map), a Colab badge and run instructions in the notebook header, a new Section 6.1 row, an updated presentation and a presentation guide with likely questions.
- **How it was checked:** I re-executed the notebook from a fresh kernel in an empty folder (no local files, data from the two public URLs only): 52 of 52 code cells ran with no errors, and I compared the test metrics of that run with the values quoted in the notebook text. I inspected the rendered slides one by one and fixed two overlapping layouts.
- **Changed or rejected:** I edited only Markdown cells and notebook metadata (no code). I removed the unused third-member placeholder row from the header.
- **Team verification:** the team confirmed on 2026-11-28 that both members had checked the whole notebook and recorded that confirmation in notebook Section 6.4 and the "Team verification" lines in this log. The statement reflects the team's own confirmation, not a check made by the AI.
- **Limit of the AI checks:** I abandoned a planned second run with older library versions because the package download stalled, so the notebook was only tested with the library versions printed in its setup cell. The AI could not run the notebook inside Google Colab itself.

### 11. Presentation for an 8 to 10 minute slot, speaker notes and study guide (2026-12-04, Claude Code, support)
- **Task:** I resized the presentation to an 8 to 10 minute slot with speaker notes and wrote a study guide that explains the technical aspects and gives the full words of every abbreviation, with Claude supporting the rewrite.
- **AI output:** a rewritten `presentation/make_slides.py` (12 main slides, a questions slide and backup slides, each with a spoken script), the rebuilt PowerPoint file, speaker notes with a time estimate per slide, and a project overview document.
- **How it was checked:** I ran no new analysis and introduced no new numbers. I took every figure in the slides and the script from the executed notebook outputs. I copied sensor names and units from the notebook's sensor table. I rendered the deck to PDF and inspected every slide for layout.
- **Changed or rejected:** the earlier deck was too long for the slot, so I moved the P-diagram, the full limitations list and the qualitative comparison to backup slides. I trimmed a first script of 1,245 words (about 10 minutes) to 1,155 words (about 9 minutes at 125 words per minute; an estimate from the word count, not a timed rehearsal). The expansion of "FD" in FD001 is not given in the NASA readme, so I did not invent one.

### 12. PDF copies and an animated slide deck (2026-12-04, Claude Code, support)
- **Task:** I prepared PDF versions of the presentation material and an animated version of the slides for presenting, with Claude supporting the conversion.
- **AI output:** PDF copies converted from the existing files (no content change) and an animated web deck with the same main slides and speaker notes.
- **How it was checked:** the animated deck reuses the numbers and the script of the PowerPoint deck. I previewed its layout slide by slide. The preview could not show the figures or play the animations, so those need a check in Present mode by the team.

### 13. Static dashboard for GitHub Pages (2026-12-09, Claude Code, support)
- **Task:** I published the dashboard as a GitHub Pages site, improved its visual design, and added a button that links to the repository, with Claude supporting the build.
- **AI output:** a first version of `dashboard/export_static.py` (runs the models once and exports per-cycle predictions for the 100 test engines), `docs/index.html` (a static page that recomputes the metrics, charts and maintenance policy in the browser) and the dashboard screenshots in the README.
- **How it was checked:** I opened every tab in a headless browser at desktop, dark-mode and phone sizes with no errors. I compared the policy table computed in the browser with the notebook: Random Forest (margin 18.3, 14.0 cycles given up) and Linear Regression (33.0, 18.1) are identical.
- **Changed or rejected:** the LSTM retrained on the export machine does not reproduce the notebook exactly (test RMSE 14.09 against 13.86; margin 14.7 against 12.4). I did not hide or adjust this: the page states the difference on its About tab, and the notebook remains the reference. I left the "Score your own data" tab out of the static page because it needs a running model.

## What the AI did not do
- It did not write the team verification statements on its own. Notebook Section 6.4 records what the two team members confirmed they checked.
- It did not choose results. Where the outcome was unexpected (the Random Forest matching or beating the LSTM on overall test error), the notebook reports it as found.
- It did not quote results from the reviewed papers that were not confirmed in the papers themselves.
