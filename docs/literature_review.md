# Literature Review Sources (Guideline Step 3)

Five papers from 2020 to 2025, all on turbofan RUL prediction or RUL-driven maintenance. Bibliographic details were verified against Crossref metadata on 2026-10-09. Method descriptions come from the abstracts and publisher pages. The team must read each full paper before writing the notebook table, and must not quote RMSE or score values that were not checked in the paper itself.

## 1. Chen et al. (2021): LSTM with attention and handcrafted features
- Z. Chen, M. Wu, R. Zhao, F. Guretno, R. Yan, X. Li, "Machine Remaining Useful Life Prediction via an Attention-Based Deep Learning Approach," IEEE Transactions on Industrial Electronics, vol. 68, no. 3, pp. 2521-2531, Mar. 2021. doi:10.1109/TIE.2020.2972443
- Technique: an LSTM learns sequential features from raw sensor data; an attention mechanism weights the importance of features and time steps; learned features are fused with handcrafted, domain-knowledge features.
- Pros: attention highlights which time steps matter; fusing handcrafted features adds domain knowledge.
- Cons: more components to tune; still mostly a black box.
- Check in full paper: which datasets were used (the abstract says two real datasets) and the reported results.

## 2. Hong et al. (2020): CNN-LSTM-BiLSTM with dimensionality reduction and SHAP
- C. W. Hong, C. Lee, K. Lee, M.-S. Ko, D. E. Kim, K. Hur, "Remaining Useful Life Prognosis for Turbofan Engine Using Explainable Deep Neural Networks with Dimensionality Reduction," Sensors, vol. 20, no. 22, art. 6626, 2020. doi:10.3390/s20226626
- Technique: a network combining 1D convolution, LSTM and bidirectional LSTM; dimensionality reduction to cut the number of sensor inputs; SHAP (Shapley additive explanations) to show which sensors drive predictions.
- Pros: directly tackles the black-box problem and the curse of dimensionality; reduced inputs lower complexity and overfitting.
- Cons: a deeper hybrid model is heavier to train than a single LSTM.
- Relevance: supports adding feature-importance analysis to our project.

## 3. Mo et al. (2021): Transformer encoder with gated convolutional unit
- Y. Mo, Q. Wu, X. Li, B. Huang, "Remaining useful life estimation via transformer encoder enhanced by a gated convolutional unit," Journal of Intelligent Manufacturing, vol. 32, no. 7, pp. 1997-2006, 2021. doi:10.1007/s10845-021-01750-x
- Technique: self-attention captures short- and long-term dependencies; a gated convolutional unit restores local context that attention can miss. Evaluated on C-MAPSS, with ablation studies.
- Pros: models long sequences without recurrence; strong benchmark results reported.
- Cons: higher model complexity and data needs than an LSTM; limited interpretability.
- Relevance: represents the state of the art that our simpler LSTM is compared against qualitatively.

## 4. Asif et al. (2022): LSTM with sensor selection and improved piecewise-linear labels on C-MAPSS
- O. Asif, S. A. Haider, S. R. Naqvi, J. F. W. Zaki, K.-S. Kwak, S. M. R. Islam, "A Deep Learning Model for Remaining Useful Life Prediction of Aircraft Turbofan Engine on C-MAPSS Dataset," IEEE Access, vol. 10, pp. 95425-95440, 2022. doi:10.1109/ACCESS.2022.3203406
- Technique: correlation-based selection of sensors that trend with RUL, moving-median smoothing, dimensionality reduction, an improved piecewise-linear degradation model to set the RUL label, and a deep LSTM. Tested on all four C-MAPSS subsets.
- Pros: closest to our pipeline; shows that preprocessing and label design matter as much as the network.
- Cons: results depend on the chosen degradation onset (RUL cap); evaluated only on simulated data.
- Relevance: justifies our sensor filtering, capped RUL target and LSTM choice.

## 5. de Pater, Reijns and Mitici (2022): from RUL prognostics to maintenance scheduling
- I. de Pater, A. Reijns, M. Mitici, "Alarm-based predictive maintenance scheduling for aircraft engines with imperfect Remaining Useful Life prognostics," Reliability Engineering & System Safety, vol. 221, art. 108341, 2022. doi:10.1016/j.ress.2022.108341
- Technique: a 1D CNN (RUL capped at 125) trained on C-MAPSS FD001 to FD004 produces periodically updated RUL prognostics; alarms trigger maintenance scheduling with a safety factor; an integer linear program assigns aircraft to maintenance slots.
- Key finding: with the alarm-based framework, engine failure costs were only 7.4% of total maintenance cost (confirmed in the abstract, 2026-10-10). The claim that imperfect prognostics raised total cost by about 24% compared with perfect prognostics is NOT in the abstract and has not been checked in the full text; do not quote it.
- Pros: links prediction accuracy to maintenance cost, which most RUL papers skip.
- Cons: a more complex optimization layer; cost parameters are assumed.
- Relevance: supports our maintenance threshold rule (remove when predicted RUL <= tau) and the engineering recommendations section.

## Gaps and how this project contributes (draft for the notebook)
| Gap in the literature | What this project does |
|---|---|
| Accuracy (RMSE, score) is reported, but computational cost against simple baselines is rarely compared | Report training and inference time for LSTM, Random Forest and Linear Regression on the same split |
| Deep models are hard to interpret (Hong et al. is an exception) | Add feature importance (Random Forest importances and permutation importance on the LSTM; SHAP optional) |
| Few papers turn RUL into maintenance decisions (de Pater et al. is an exception) | Apply a simple threshold policy with a safety margin and count early removals, late removals and wasted cycles |
| Symmetric metrics hide late, dangerous predictions | Report the asymmetric PHM08 score next to RMSE and analyze late predictions separately |
| Little real-time or observability integration | Optional: simulate streaming sensor data and a live health indicator (OpenTelemetry/Grafana style) |

## Background references already used in the Assignment 2 report
- Saxena, Goebel, Simon, Eklund (2008), PHM08: dataset paper and PHM08 score (required citation).
- Zheng et al. (2017), ICPHM: early LSTM for RUL with a capped target. Outside the 2020 to 2025 window, so use it only as background, not as one of the 3 to 5 reviewed papers.
