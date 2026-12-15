# Model Evaluation Plan

## 1. Baselines (mandatory)

| Task | Baseline | Purpose |
|---|---|---|
| Regression | Mean predictor (training mean) | R² = 0 reference; MAE and RMSE floor |
| Regression | Group-mean predictor (mean by level × ownership) | Shows what context alone achieves |
| Classification | Prior / majority class | Accuracy ≈ 0.75 trap; ROC-AUC = 0.5 |
| Classification | Context-only Logistic Regression | Added value of resource features |

A model is "acceptable" only if it beats **both** baselines on CV metrics, with fold-level confidence intervals not overlapping the baseline.

## 2. Metrics

| Task | Primary | Secondary |
|---|---|---|
| Regression | MAE | RMSE, R², residual diagnostics, MAE by subgroup |
| Classification | Recall at the policy threshold, PR-AUC | Precision, F1, ROC-AUC, accuracy (secondary because of imbalance), confusion matrix, Brier score, calibration curve |

PR-AUC is emphasised because, with 25% positives, ROC-AUC can look optimistic (Saito & Rehmsmeier, 2015).

## 3. Generalisation assessment
1. **CV (model selection):** 5-fold GroupKFold on training schools. Report the mean ± SD.
2. **Hold-out test (final):** 20% unseen schools. Evaluated once.
3. **Temporal (Q-B):** train ≤ 2021, test 2022–2024.
4. **Train vs CV gap:** an overfitting indicator.
5. **Stability:** coefficient sign and size across folds (a coefficient that flips sign is unreliable).

## 4. Statistical uncertainty
- 95% confidence intervals for test metrics from **cluster bootstrap by school** (resample schools, 1,000 replicates).
- Model comparisons on the same folds, with paired differences across folds or the bootstrap.
- Coefficient CIs with cluster-robust standard errors.

## 5. Subgroup (fairness) analysis
For each of education level, ownership, urban/rural and region, report:
- the regression MAE and mean residual (bias);
- classification recall, precision and false-positive rate;
- the share of schools flagged vs the share actually underperforming.

Differences larger than 5 percentage points in recall or FPR are discussed as potential bias, with possible causes (data, features, base rates).

## 6. Leakage audit (checklist executed before reporting)
- [ ] No identifiers or target-derived features (automated check against the schema flags).
- [ ] The intersection of train and test `school_id` is empty (Q-A).
- [ ] All test years are later than all training years (Q-B).
- [ ] Preprocessing fitted inside the pipeline.
- [ ] The threshold and hyper-parameters were selected on validation folds only.
- [ ] Suspiciously high performance (R² > 0.9 or AUC > 0.97 with resource features) triggers an investigation.
- [ ] Demonstration: report the random-split vs group-split difference *with the lag feature included*, to evidence the leakage effect quantitatively.

## 7. Model comparison
Compare models side by side: features, parameters, CV metrics ± SD, test metrics with CIs, calibration, subgroup gaps and interpretability. Selection criteria, in order:
1. Validity (passes the leakage audit).
2. Beats the baselines.
3. Primary metric.
4. Simplicity and interpretability.
5. Subgroup equity.

## 8. Interpretability evaluation
- Do the coefficient signs match the conceptual framework? Unexpected signs are investigated (collinearity, confounding).
- Local explanations are checked on 10 sampled schools for plausibility.

## 9. Evaluation limitations
- Synthetic data: metrics reflect the generator's noise level, not real-world predictability.
- The bounded target with clipping affects residuals near 0 and 100.
- Cohort-relative labels shift with the cohort composition. Prevalence is fixed at 25% by definition, which may not hold for an absolute standard.
- Observational associations; possible distribution shift when applied to real data.

## 10. Evaluation report contents (template)
Configuration · data version and hash · split details · baseline vs model table · CV ± SD · test with CIs · plots (predicted vs actual, residuals, ROC, PR, calibration, confusion matrix) · coefficients and CIs · subgroup table · leakage audit checklist · limitations statement.

## References
- Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), Article e0118432. https://doi.org/10.1371/journal.pone.0118432
