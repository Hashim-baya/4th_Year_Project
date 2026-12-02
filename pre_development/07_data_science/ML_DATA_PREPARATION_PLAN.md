# ML Data Preparation Plan

## 1. The panel structure and why it matters

Each row is a **school-year**. The 100,000 reference rows come from 11,081 schools (median 10 rows per school). Rows of one school share persistent characteristics, both observed (ownership, county) and **unobserved**. The generator includes a hidden school-quality factor and autocorrelated school shocks, and real data has the same property. Consequently:

> **A random row-based split puts the same school in both training and test sets.** The model can partly memorise school-specific levels through the feature values that identify the school. Test performance then overestimates how well the model would do on a school it has never seen. This is *school-level leakage* (Kaufman et al., 2012; Roberts et al., 2017).

The effect is strongest when features include near-identifiers or persistent variables such as `previous_year_mean_score`.

## 2. Two distinct prediction questions

| Question | Real-world meaning | Correct split | Allowed extra features |
|---|---|---|---|
| **Q-A: Generalise to unseen schools** | "Given a school's resources, what performance would we expect, and is it at risk?" (e.g., schools that are new to the dataset, or a new county's data) | **Group split by `school_id`**: `GroupShuffleSplit` (hold-out) + `GroupKFold` (CV) | Resource and context features only. **Exclude** `previous_year_mean_score`. |
| **Q-B: Forecast next year for known schools** | "Which currently monitored schools are likely to underperform next year?" | **Temporal split**: train on years ≤ Y, test on years > Y (e.g., train 2015–2021, test 2022–2024); CV with expanding-window folds by year | `previous_year_mean_score`, plus resources measured before the exam |

The primary research questions (RQ3, RQ4) are evaluated under **Q-A** (default). Q-B is reported as a secondary scenario. **Never mix them:** a model with the lag feature evaluated on a random split answers neither question.

Optional strict variant of Q-B: test only on schools *and* years unseen (group + temporal), to assess both kinds of generalisation together.

## 3. Training, validation and test data

| Partition | Q-A (default) | Q-B |
|---|---|---|
| Test (hold-out) | 20% of **schools** (all their years), stratified by education level; untouched until final evaluation | Years 2022–2024 |
| Training | Remaining 80% of schools | Years 2015–2021 |
| Validation | 5-fold `GroupKFold` on the training schools: model selection, threshold choice, preprocessing choices | Expanding-window folds: train ≤ 2018 → validate 2019; ≤ 2019 → 2020; ≤ 2020 → 2021 |

Seeds are fixed (e.g., 42) and recorded. The test set is used **once**, for the final reported metrics.

## 4. Cross-validation

- `GroupKFold(n_splits=5)` with `groups=school_id`. Report the mean ± SD across folds.
- For classification, check that every fold contains both classes. With a 25% positive rate and about 2,000 schools per fold, this is satisfied. `StratifiedGroupKFold` may be used to balance class proportions.
- All preprocessing sits **inside** a scikit-learn `Pipeline`/`ColumnTransformer`, so it is re-fitted on each training fold.

## 5. Feature selection

1. Start from the eligible list in the schema (`model_training_use = feature`).
2. Remove exact linear redundancies: `untrained_teachers`, `classrooms_needing_repair`, `total_textbooks`.
3. Avoid composite-plus-component combinations: use **either** `resource_availability_score` **or** its components (PTR, TPR, PPC, trained ratio), and **either** `infrastructure_score` **or** the facility flags.
4. Keep `urban_rural` **or** `geographical_location`, not both. Prefer `region` (8 levels) over `county` (47) for linear models.
5. Check VIF (target < 5; investigate > 10).
6. Optional: L1-regularised Logistic Regression for sparsity, with an explicit report of the selected features. Avoid univariate p-value screening on the full data, which leaks.
7. The final feature list is fixed **before** looking at test results.

## 6. Leakage prevention rules

| Rule | Detail |
|---|---|
| L1 | Never use `mean_exam_score`, `performance_category` or `underperformance_status` as features for either target. |
| L2 | No feature derived from the target (e.g., a school's mean score across all years, or the cohort rank). |
| L3 | Do not use `school_id`, `record_id` or `school_name` as features; using an ID memorises schools. |
| L4 | `previous_year_mean_score` is used only in Q-B, with a temporal split. |
| L5 | Fit preprocessing (imputation, scaling, encoding, target encoding of county) on training folds only. |
| L6 | Aggregate features (e.g., county medians) are computed from training data only. |
| L7 | Timing: features must be available before the examination. `annual_resource_expenditure` (end-of-year) is excluded by default. |
| L8 | The underperformance label is defined from **all** scores of a cohort *before* splitting. This is a label definition (like a policy threshold), not a learned parameter. Model thresholds are tuned on validation folds only. |
| L9 | De-duplicate **before** splitting. Duplicates across splits are a direct leak. |

## 7. Preprocessing

| Feature type | Steps (inside the pipeline) |
|---|---|
| Continuous / ratio | Median imputation (+ missing indicator where > 2% missing) → optional log transform (funding per pupil, enrollment) → `StandardScaler` |
| Bounded proportions (trained ratio) | Median imputation → scaling |
| Nominal categorical (ownership, region, type, level, urban/rural) | Impute "Unknown" → `OneHotEncoder(handle_unknown="ignore", drop="if_binary")` |
| Ordinal (building condition, materials availability, library access) | Ordinal encoding with documented order |
| Binary flags (Yes/No) | 1/0 |

## 8. Regression preparation
- Target: `mean_exam_score` (non-null, within [0, 100]) after cleaning.
- Inspect the target distribution (approximately symmetric; bounded at 0 and 100, with clipping at 0 in 24 rows). No transformation is needed.

## 9. Classification preparation
- Target: `underperformance_status` ∈ {0, 1}. Recompute it after cleaning with the documented cohort rule, so that it is consistent with the cleaned scores.
- Class balance: about 25% positive (moderate imbalance). Use `class_weight="balanced"` or threshold tuning. Do not oversample before splitting.

## 10. Evaluation
See [MODEL_EVALUATION_PLAN.md](MODEL_EVALUATION_PLAN.md).

## 11. Reproducibility
- Fixed seeds for splits and models; record library versions (`sklearn.__version__`, etc.).
- Persist the exact list of school IDs in each split (a CSV of `school_id, split`).
- Store the pipeline object (joblib) with its configuration and the dataset version hash.
- A notebook-to-module rule: any function used for reported results lives in a tested module.

## 12. Verified baseline on the synthetic reference data (sanity check)

From `validate_dataset.py` (GroupKFold, resource and context features, no lag):
- Linear Regression: R² = 0.641, MAE = 5.60, RMSE = 7.01 (mean baseline R² ≈ 0, RMSE = 11.70).
- Logistic Regression (balanced): ROC-AUC = 0.893, recall = 0.81, precision = 0.58, F1 = 0.68 (majority-class accuracy 0.75).
- Q-B temporal with lag: R² = 0.721, MAE = 4.92.

These confirm learnability without leakage-level performance. They are verification baselines, not research results.

## References
- Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining. *ACM TKDD, 6*(4), Article 15.
- Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929.
