# Presentation guide

- Slides: [`ISE518_G7_Presentation.pdf`](ISE518_G7_Presentation.pdf) (viewable on GitHub) and `ISE518_G7_Presentation.pptx` (with speaker notes on every slide).
- Rebuild after editing: `pip install python-pptx pillow`, then `python presentation/make_slides.py` from the repository root.

The talk is a guided walkthrough of the notebook: slides follow the six notebook sections in order, and the footer of every slide names the section it summarizes. Keep the notebook open in Colab in a second tab so any slide can be backed up by the cell that produced it.

## Time plan (about 12 minutes plus questions)

Adjust to the slot announced by the instructor. If time is short, drop slides 11 and 13 first (interpretability and the optional dashboard).

| Slides | Notebook section | Content | Minutes |
|---|---|---|---|
| 1 to 2 | Header | Title, roadmap, how to run | 1.0 |
| 3 to 5 | 1 | Problem, P-diagram and challenges, related work and gaps | 2.5 |
| 6 to 7 | 2 | Data, preparation pipeline, leakage prevention | 2.0 |
| 8 | 3 | Models, LSTM experiments, baselines | 1.25 |
| 9 to 11 | 4 | Test results, error by RUL range, permutation importance | 2.5 |
| 12 to 15 | 5 | Decision rule, dashboard, recommendations, limitations | 2.75 |
| 16 | 6 | AI use and reflection | 0.5 |
| 17 to 18 | 5.5 | Conclusion, questions | 0.5 |

## Questions to prepare for

Each answer points to the notebook section that holds the evidence.

1. **Why cap the RUL at 125?** Early in life the sensors show no degradation, so a linear label would ask the model to predict something the data do not contain. The cap is the usual piecewise-linear label (Section 2.4). It costs 1.2 to 1.4 cycles of RMSE on the 11 test engines above the cap (Section 4.1).
2. **How was data leakage prevented?** The split is by engine, never by row or window, so neighboring cycles of one engine cannot sit in both sets. The scaler is fit on training engines only. Hyperparameters and safety margins are chosen on validation engines only. The test set is used once, in Section 4 (Sections 2.4, 3.4, 5.1).
3. **The Random Forest has a lower test RMSE. Why recommend the LSTM?** Overall they tie: the half-cycle gap is inside the LSTM's seed-to-seed variation (Section 4.1.1). Removal decisions are taken near failure, where the LSTM's MAE is 2.0 against 3.6 cycles (Section 4.3), so it needs a smaller safety margin and gives up less life (Section 5.1). The Random Forest is kept as a second opinion.
4. **Why did validation and test rank the models differently?** Only 20 validation engines; the two models are within one cycle. This is stated as a limitation (Section 4.9).
5. **Why the PHM08 score as well as RMSE?** RMSE is symmetric. A late prediction risks an in-service failure, an early one only wastes life. PHM08 penalizes late errors more (Sections 3.2, 5.2).
6. **How was the safety margin chosen?** The 95th percentile of validation errors in the decision zone, per model. The test set was never used to set it (Section 5.1).
7. **Is "zero late removals" a strong result?** No. Only 26 to 30 test engines reached the decision zone, so it is a small-sample result and is presented that way (Section 5.1).
8. **Why not a Transformer or attention model?** On single-regime FD001 a simple LSTM and a well-featured Random Forest already capture most of the signal. More complex models are more likely to pay off on FD002 to FD004 (Sections 3.1, 5.5).
9. **What was the most important hyperparameter?** Window length (validation RMSE 15.3, 13.8, 12.2 for L = 20, 30, 40). A second layer hurt. Scaling the target to y/125 was essential for convergence (Sections 3.3, 3.4).
10. **Would this work on a real fleet?** Not as is: the data are simulated, with one operating regime and one fault mode, no maintenance actions, and no uncertainty estimate (Sections 4.9, 5.4).
11. **Why are no numbers from the papers compared with yours?** Their subsets, caps and test protocols differ, and their numbers were not checked in the full texts (Section 4.8).
12. **How did you use AI, and how do you know the results are right?** Section 6: the first LSTM was rejected after inspecting its outputs, a float32 issue was caught by an assertion, two wrong claims about sensors were corrected against the plots, and all citations were checked against Crossref. Be ready to say what each of you checked personally (Section 6.4).
