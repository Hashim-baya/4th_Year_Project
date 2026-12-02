# Modelling Plan

## 1. Linear Regression

| Item | Plan |
|---|---|
| Objective | Predict school `mean_exam_score`, and describe the direction and size of its association with resource indicators, controlling for context |
| Target | `mean_exam_score` (0–100, synthetic standardised scale) |
| Predictors (Q-A default) | `pupil_teacher_ratio` (or log), `textbook_to_pupil_ratio`, `pupils_per_classroom`, `trained_teacher_ratio`, `infrastructure_score`, `teacher_availability`, `teacher_experience_average`, `log_funding_per_pupil`, `log_enrollment`, `school_ownership`, `urban_rural`, `education_level`, `region` (+ missing indicators) |
| Q-B additions | `previous_year_mean_score`, `is_new_school` |
| Estimator | `sklearn.linear_model.LinearRegression` (OLS). Optional `Ridge` (α by CV) if VIF > 10. `statsmodels.OLS` for standard errors, CIs and p-values on the training data |
| Preprocessing | As in the [ML data preparation plan §7](ML_DATA_PREPARATION_PLAN.md#7-preprocessing) |
| Split | Group hold-out (20% of schools) + 5-fold GroupKFold on training; temporal for Q-B |
| Training | Fit the pipeline on the training partition; final refit on the full training partition after CV |
| Cross-validation | 5-fold GroupKFold, mean ± SD for MAE, RMSE, R² |
| Metrics | **MAE** (average absolute error in score points; robust and interpretable), **RMSE** (penalises large errors), **R²** (share of variance explained vs the mean baseline) |

**Assumptions and checks**

| Assumption | Check | Remedy |
|---|---|---|
| Linearity | Residuals vs fitted; partial residual plots per feature | Log or capped transforms (PTR, TPR); spline terms as a sensitivity analysis |
| Independence of errors | Repeated schools violate it, which affects inference (SEs), not point predictions | **Cluster-robust standard errors by school_id** in statsmodels |
| Homoscedasticity | Residuals vs fitted; Breusch–Pagan | Robust (HC3/cluster) SEs |
| Normality of residuals | Q–Q plot (matters for small-sample inference only) | Not critical at n ≈ 80k |
| No perfect multicollinearity | VIF; condition number | Drop redundant features; ridge |

**Coefficient interpretation.** With standardised inputs, β_j is the expected change in predicted score per 1 SD of feature j, holding the others fixed. This is *conditional association*, not effect. Report 95% CIs (cluster-robust).

**Residual analysis.** Residual histogram; residuals by group (region, ownership, level) to detect systematic under- or over-prediction (a fairness signal); the largest residuals reviewed for data errors.

**Overfitting and underfitting.** With about 20 parameters and about 80k rows, overfitting is unlikely. Compare train and CV error (a gap > 10% is investigated). Underfitting is expected to some degree because of non-linearities and unobserved factors. Report it honestly and test a non-linear comparison model (e.g., gradient boosting) **only as a benchmark** of how much signal the linear form misses.

**Multicollinearity.** Expected between PTR and PPC (both scale with enrollment and resources), and between the infrastructure score and its components. Mitigation: the feature-selection rules in the preparation plan, VIF reporting and ridge.

**Limitations.** Associational; omitted variables (intake, leadership); synthetic relationships; bounded target (predictions can fall outside 0–100, so clip for display and flag them).

## 2. Logistic Regression

| Item | Plan |
|---|---|
| Classification objective | Estimate P(school is underperforming | features), to prioritise schools for **further investigation** |
| Target definition | `underperformance_status` = 1 if `mean_exam_score` < the 25th percentile of the (year × level) cohort |
| Threshold justification | **Supervisor-approved** relative quartile definition, fixed before modelling and not tuned (see the [Dataset Generation Report §3.6](../../dataset/documentation/DATASET_GENERATION_REPORT.md#36-underperformance-target)). It flags the lowest quarter of comparable schools (same year and level), which suits screening for review; it does not identify schools below an absolute standard. Sensitivity analysis: the bottom 20% and 30%, and an absolute cut-off of 40 |
| Predictors | Same as Linear Regression (Q-A), never including the score or its bands |
| Estimator | `LogisticRegression(penalty="l2", C tuned on {0.01, 0.1, 1, 10}, solver="lbfgs", max_iter=2000)` |
| Preprocessing | Same pipeline |
| Class distribution | ≈ 25% positive overall, and in every year × level cohort by construction |
| Class imbalance | `class_weight="balanced"` vs unweighted, compared by PR-AUC and recall at the policy threshold. No resampling before splitting |
| Split and CV | As for regression (`StratifiedGroupKFold` preferred) |
| Probability estimates | `predict_proba`. Check calibration (reliability curve, Brier score). Note that class weighting distorts calibration: report calibrated probabilities (`CalibratedClassifierCV` inside CV) when probabilities are displayed to users |
| Evaluation metrics | Accuracy, precision, recall, F1, ROC-AUC, **PR-AUC**, confusion matrix, Brier score |

**Decision threshold policy.** The default threshold of 0.5 is not assumed to be optimal. The policy is: *choose the lowest threshold that achieves recall ≥ 0.80 on validation folds*, and report the precision achieved. The chosen threshold is stored with the model and displayed in the UI. Users may explore other thresholds interactively, but saving one creates a new model configuration.

**Why recall matters.** The purpose is to *screen* schools for further investigation. A **false negative** (a struggling school not flagged) means that a school that may need support is overlooked, and the cost of missing it is high. A **false positive** (an adequate school flagged) costs an unnecessary review, which is lower but not zero: reviewer time, and potential stigma if flags are misused. Prioritising recall therefore suits screening, *provided that*:
- precision is reported, so decision-makers know what proportion of flags are true;
- flags trigger **review**, not sanctions or automatic resource changes;
- the trade-off is shown with PR curves and a threshold slider.

| Error | Consequence | Mitigation |
|---|---|---|
| False negative | A school needing support is missed | Recall target; periodic re-scoring; human local knowledge |
| False positive | Wasted review effort; risk of stigma | Precision reported; "flag for review" language; confidential handling |

**Coefficient interpretation.** exp(β_j) is the odds ratio per SD (standardised) of feature j. Report it with CIs (statsmodels Logit, cluster-robust).

## 3. Optional comparison models (benchmarks only, not deployable)
- `DummyRegressor(strategy="mean")`, `DummyClassifier(strategy="prior")`: mandatory baselines.
- A context-only model (ownership, location, level, region): shows how much resource features add.
- `HistGradientBoosting`: measures the non-linear signal missed by the linear models. "Could" priority.

## 4. Experiment log template

| Exp ID | Date | Question (Q-A/Q-B) | Data version | Features | Model / params | Split / seed | CV metrics (mean ± SD) | Test metrics | Notes |
|---|---|---|---|---|---|---|---|---|---|
