# AI Use Log (feeds notebook Section 6: AI Use and Reflection)

Record every significant use of an AI tool as it happens. The guidelines ask how each AI output was verified, modified or rejected, not just that AI was used. Only write what actually happened; the team adds its own verification notes.

## Entry template
- Date:
- Tool:
- Task:
- What the AI produced:
- How we verified it:
- What we changed or rejected, and why:

## Entries

### 2026-09-26: Assignment 2 report (Claude, claude.ai)
- Task: draft the 2-page LaTeX report (problem characterization, formulation and P-diagram, dataset) from the team's proposal.
- What the AI produced: the LaTeX source and PDF, the mathematical formulation, the P-diagram and the dataset table.
- How it was checked during drafting: dataset counts and lifetimes were computed by downloading the official NASA archive and the course CSV, not copied from secondary sources. This revealed that the NASA readme swaps the FD004 train and test engine counts (files contain 249 and 248). The PHM08 score formula was taken from the Saxena et al. (2008) paper inside the NASA archive.
- Changes: wording was trimmed to fit 2 pages; one market statistic and one reference were dropped for space.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-10-09: Alignment with the project guidelines (Claude, claude.ai)
- Task: map the instructor guidelines onto a notebook plan consistent with the submitted report, and find 2020 to 2025 literature.
- What the AI produced: docs/notebook_plan.md and docs/literature_review.md (five papers).
- How it was checked: authors, titles, venues, volumes, pages and DOIs of all five papers were checked against Crossref metadata; method summaries came from abstracts and publisher pages. The 2017 LSTM paper used in the report was flagged as outside the required 2020 to 2025 window.
- Still to do by the team: read the full papers, confirm the summaries, and check any reported numbers before citing them.

### 2026-10-09: Repository setup and notebook Sections 1 and 2 (Claude Code, Fable 5.1 for planning, Opus 5.5 for implementation)
- Task: set up git and a private GitHub repository, write the README, and build notebook Sections 1 (problem characterization, formulation, P-diagram, dataset, literature review) and 2 (data loading, quality checks, exploration, preprocessing, windowing, baseline features).
- What the AI produced: .gitignore, README.md, the notebook header, setup cell and Sections 1 and 2.
- How it was checked: both data URLs were downloaded and their contents listed before writing the loaders; Section 1 text reuses the wording, statistics and references of the submitted report (report/assignment2/A2-G7.tex) and the Crossref-checked entries in docs/literature_review.md; every section was executed top to bottom with nbconvert before committing, and the printed data checks (row counts, engine lifetimes, RUL consistency, test history lengths) were compared with the values recorded in the project notes.
- Changes: no RMSE or score values from the reviewed papers were quoted, because they have not yet been checked in the full papers. The literature table's "Gap" column was reworded as "Opportunity for this project" so it does not claim weaknesses of the papers that were not checked in the full texts. Two AI drafts were corrected after inspecting the executed outputs: (1) the coefficient of variation was dropped as the criterion for constant sensors, because the informative fan speeds s_8 and s_13 also have a tiny coefficient of variation; the number of distinct values is used instead; (2) the first draft said all speed sensors rise toward failure, but the sensor plots show the core speeds s_9 and s_14 rise in some engines and fall in others (correlation with RUL only about -0.39 and -0.31), so the text was corrected. The sensor names and units were checked against Table 2 of the Saxena et al. (2008) paper inside the NASA archive.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-10-09: Notebook Section 3, modeling and experiments (Claude Code, Opus 5.5)
- Task: implement the metric functions, the LSTM, the one-factor-at-a-time experiments (layers, learning rate, window length; units in full mode) and the Linear Regression and Random Forest baselines.
- What the AI produced: Section 3 code and Markdown.
- How it was checked: the PHM08 score function was tested on hand-computed values (an error of -13 and of +10 both give e - 1, and late errors cost more than early ones of the same size); the notebook was executed top to bottom and the results were reproduced in three separate runs (identical to one decimal place); the test set is not used anywhere in Section 3.
- What was rejected and changed: the first LSTM version, trained on the raw target in cycles, was rejected after inspecting its outputs. Every run used all 40 epochs, two configurations collapsed to a constant prediction (R^2 about 0), and the baseline LSTM (validation RMSE about 23) was worse than Linear Regression (about 17.6). A separate probe script showed that scaling the target to y / R_MAX, with more epochs and early stopping, fixed convergence (baseline RMSE about 13.8). This change and the reason for it are documented in Section 3.3. The experimental findings were written only after the run, from the printed results, instead of being drafted in advance.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-10-09: Notebook Section 4, evaluation and results (Claude Code, Opus 5.5)
- Task: final test evaluation of the three models, error analysis by RUL range, test trajectories, worst-case analysis, permutation importance, qualitative comparison, pros and cons, limitations.
- What the AI produced: Section 4 code and Markdown, plus a seed-robustness check (retraining the LSTM and Random Forest with two extra seeds) that was not in the original plan. It was added because the two models were within one cycle on validation.
- How it was checked: the code was executed first and all discussion text was written afterwards from the printed tables and the figures, which were inspected one by one; every number quoted in the text was compared with the outputs; the deliverable was then re-executed and reproduced the same test results. Two draft sentences were corrected for overstating the data (the mid-life bias range, and how far the worst engines' sensor levels sit from the fleet).
- Notable outcome reported as found, not as expected: on the test set the Random Forest slightly beats the LSTM on RMSE and PHM08 score, reversing the validation ranking; the LSTM is clearly better only close to failure. The text reports this rather than claiming the LSTM is better overall. No numbers from the reviewed papers were compared with ours, because their protocols differ.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-10-10: Notebook Section 5, engineering interpretation and recommendations (Claude Code, Opus 5.5)
- Task: simulate the maintenance threshold rule on the test engines, set safety margins, write risks, recommendations, deployment needs, discussion, and the optional streaming dashboard.
- What the AI produced: Section 5 code and Markdown. The safety margin of each model is set from its validation errors near failure (95th percentile), so the test set is never used to choose it.
- How it was checked: a built-in consistency check asserts that the per-cycle predictions at each engine's last cycle equal the Section 4 test predictions. This check failed for the Random Forest at first: the window features, computed in float32 with a batched einsum, differed by about 1e-7 depending on batch size, which flipped some tree splits (up to 0.16 cycles). The feature function in Section 2 was changed to float64 with per-window sums, the whole notebook was re-run, and every number quoted in Sections 3 and 4 was re-checked and updated where it changed (Random Forest seed mean 13.53 to 13.54, one bias value 4.6 to 4.7). Timing statements were rewritten as ranges because training time varies between runs (about 50 to 65 s for the LSTM).
- What was rejected or corrected: draft wording "twice as accurate" near failure was changed to "nearly twice" (MAE 2.0 against 3.6), and the smoothing gain was corrected from "1 to 2" to "about 1 to 2.5" cycles, to match the printed tables. The sweep figure showed that at the same margin the LSTM does not give up less life than the Random Forest; the text attributes the LSTM's advantage to the smaller margin it needs, not to the rule itself.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-10-10: Notebook Section 6 and header summary (Claude Code, Opus 5.5)
- Task: draft Section 6 (AI Use and Reflection) from this log, and write the header summary of the main findings.
- What the AI produced: a table of significant AI contributions with verification and changes, a reflection, and an empty "Team verification" subsection.
- How it was checked: every row of the Section 6 table corresponds to an entry in this log; the header numbers were compared with the final executed outputs; the complete notebook was executed from a fresh kernel (118 cells, no errors, about 8 minutes on CPU).
- Left for the team: Section 6.3 (what each member personally verified) and the "Team verification" lines in this log must be written by the team; the AI did not fill them in. (Completed on 2026-11-28, see the last entry.)

### 2026-10-10: Dashboard, final report, slides and Section 6 update (Claude Code, Opus 5.5)
- Task: build an interactive web dashboard on the notebook models, a final report (LaTeX/PDF and Word) and a presentation, and complete Section 6.
- What the AI produced: `dashboard/` (Streamlit app and pipeline module), `report/` (LaTeX source; named `final_report/` during development, PDF, Word version, figures exported from the notebook and dashboard screenshots), `presentation/` (16-slide PowerPoint with speaker notes, generated by a script), Section 6.3 (checks run by the AI) and a Section 6.4 checklist for the team.
- How it was checked: the dashboard re-implements the notebook pipeline and reproduces its test results exactly (RMSE 13.86, 13.58, 16.13; margins 12.4, 18.3, 33.0; 9.9 cycles given up; alert at cycle 194 with true RUL 27); every tab was exercised with Streamlit's headless test runner with no exceptions. Every number in the report and slides was copied from the executed notebook outputs. The rendered PDF, Word file and slides were inspected page by page.
- Corrections: a control character in Section 3.3 ("\a" escape turning "$\approx$" into a bell character) was found while preparing the report and fixed. The de Pater et al. 7.4% failure-cost figure was confirmed against the paper's abstract (IDEAS/RePEc listing) and is now quoted in Section 1.8; the "about 24%" figure in docs/literature_review.md is not in the abstract, the full text could not be accessed, so it is not quoted anywhere.
- Not done by the AI on purpose: the team verification statements (notebook Section 6.4 and the "Team verification" lines above) describe what the team members personally checked and must be written by them. (Completed on 2026-11-28, see the last entry.)

### 2026-11-12: Assignment 3 EDA notebook (Claude Code)
- Task: build the Assignment 3 exploratory data analysis notebook (a separate course deliverable, not part of this repository) on the project dataset, following the assignment instructions.
- What the AI produced: the full notebook (loading, cleaning, z-score outliers, univariate, correlation and significance tests, statsmodels OLS, time-series summaries, seasonal decomposition, two dashboard figures) and the Markdown findings after each step.
- How it was checked: the notebook was executed top to bottom with no errors, and every number in the Markdown findings was compared against the printed outputs. The first draft had wrong values (stage-to-stage T50 shift, mean life per group, multiple-regression R^2 and RMSE, ADF result on the differenced series) and an overstated Weibull fit (KS p = 0.013); these were corrected before delivery.
- Changes: the assignment's generic variables (lifetime, pressure, temperature, team, provider) were mapped to C-MAPSS equivalents, and categorical variables were derived (health stage, life group) because FD001 has none.
- Team verification: reviewed by both team members before submission (see notebook Section 6.4).

### 2026-11-28: Submission packaging (Claude Code, Fable 5.2)
- Task: prepare the single-URL submission: a public repository with the notebook openable in Google Colab, setup instructions, updated slides, and a check against the submission requirements and the assessment rubric.
- What the AI produced: the repository layout and README (Colab link, setup, rubric map); a Colab badge and run instructions in the notebook header; a new Section 6.1 row; an updated presentation (18 slides: added a roadmap slide, an AI-use slide, notebook-section footers and a time budget in the speaker notes) and a presentation guide with likely questions.
- How it was checked: the notebook was re-executed from a fresh kernel in an empty folder (no local files, data from the two public URLs only) with the development library versions (52 of 52 code cells, no errors); the test metrics of that run were compared with the values quoted in the notebook text. The rendered slides were inspected one by one and two overlapping layouts were fixed.
- Changes: only Markdown cells and notebook metadata were edited (no code); the unused third-member placeholder row was removed from the header.
- Team verification: the team confirmed on 2026-11-28 that both members had checked the whole notebook. At the team's request the AI worded that confirmation as notebook Section 6.4 and the "Team verification" lines above; the statement reflects the team's own confirmation, not a check made by the AI.
- Limit of the AI checks: a planned second run with older library versions was abandoned because the package download stalled, so the notebook was only tested with the library versions printed in its setup cell. The AI could not run the notebook inside Google Colab itself; a team member must open the Colab link in a signed-out browser window and run it once before submitting.
