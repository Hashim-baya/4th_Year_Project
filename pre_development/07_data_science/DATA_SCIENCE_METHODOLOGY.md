# Data Science Methodology

The methodology follows the CRISP-DM phases (Chapman et al., 2000), adapted to school-year panel data and a decision-support context. This document is the umbrella. Detailed plans are in:

- [ML_DATA_PREPARATION_PLAN.md](ML_DATA_PREPARATION_PLAN.md): splitting, leakage, preprocessing
- [FEATURE_ENGINEERING_PLAN.md](FEATURE_ENGINEERING_PLAN.md)
- [MODELING_PLAN.md](MODELING_PLAN.md): Linear and Logistic Regression
- [MODEL_EVALUATION_PLAN.md](MODEL_EVALUATION_PLAN.md)

All work in Phase C is done in Jupyter notebooks on a **copy** of the raw dataset. Reusable functions are then ported to the application's analytics core.

**Approved basis.** The supervisor has approved the synthetic-dataset approach and the underperformance definition (bottom quartile of the academic-year × education-level cohort). Both are fixed inputs to this methodology.

## 8.0 Research workflow and notebook plan

```mermaid
flowchart LR
    A["1 Data understanding"] --> B["2 Data cleaning"]
    B --> C["3 EDA"]
    C --> D["4 Feature engineering"]
    D --> E["5 Linear Regression"]
    D --> F["6 Logistic Regression"]
    E --> G["7 Model evaluation"]
    F --> G
    G --> H["8 Interpretation and reporting"]
    G -. "issues found" .-> B
    C -. "new feature ideas" .-> D
```

*Figure 1. Data science research workflow (Phase C). Dashed arrows are iteration paths.*

| # | Notebook | Purpose | Main outputs | Answers |
|---|---|---|---|---|
| 01 | `notebooks/01_data_understanding.ipynb` | Load the raw file as text, compare it with the schema, profile types, missingness, duplicates and the panel structure (§8.1) | Schema-conformance table, missingness report, duplicate report, panel summary | Input to RQ5 |
| 02 | `notebooks/02_data_cleaning.ipynb` | Apply the ordered cleaning rules (§8.2); write `cleaned_v1`; score cleaning against the reference file and the injection log **after** cleaning | Cleaned dataset + cleaning log; detection and correction rates per issue type | RQ5 |
| 03 | `notebooks/03_exploratory_analysis.ipynb` | Distributions, disparities, correlations, group comparisons, trends (§8.3) | EDA figures and tables; disparity metrics | RQ1, RQ2 |
| 04 | `notebooks/04_feature_engineering.ipynb` | Build and document the features; leakage and timing review; VIF (§8.4) | Feature table, feature registry | RQ2–RQ4 |
| 05 | `notebooks/05_linear_regression.ipynb` | Fit and diagnose Linear Regression under Q-A (and Q-B as a secondary scenario) | Coefficients with CIs, residual diagnostics, CV metrics | RQ2, RQ3 |
| 06 | `notebooks/06_logistic_regression.ipynb` | Fit Logistic Regression; choose the threshold on validation folds; calibration | Odds ratios, threshold policy, CV metrics | RQ4 |
| 07 | `notebooks/07_model_evaluation.ipynb` | Hold-out test (used once), baselines, bootstrap CIs, subgroup analysis, leakage demonstration, the RQ5 data-quality comparison | Final evaluation tables | RQ3–RQ5 |
| 08 | `notebooks/08_interpretation_and_reporting.ipynb` | Associational interpretation, limitations, figures and tables for Chapter 4 | Findings memo | All |

Rules for all notebooks:
- run top to bottom from a clean kernel;
- set and print seeds and library versions;
- read the raw file and never modify it;
- open the reference file and the injection log only in notebooks 02 and 07, for scoring.

Functions used for reported results move into a tested module before the results are final.

---

## 8.1 Data understanding

| Step | Method | Output |
|---|---|---|
| Structure | `shape`, `columns`, `dtypes`; compare with `dataset_schema.json` | Schema conformance table |
| Column types | Classify columns as identifier, categorical (nominal or ordinal), binary, count, continuous, ratio, target | Variable-type table |
| Dimensions | Rows, schools, years, rows per school (panel balance) | Panel summary |
| Distributions | Histograms and box plots (log scale for skewed money and enrollment), frequency tables | Distribution figures |
| Missing data | Per-column and per-row missingness; missingness by group (testing for MAR); co-missingness patterns | Missingness report |
| Duplicates | Exact, key and conflicting duplicates | Duplicate report |
| Data quality | Run the validator (`validate_dataset.py`) or the application's validation module | Validation report |
| Statistical summary | Mean, median, SD, IQR, skewness, min and max per numeric variable | Summary table |

## 8.2 Data cleaning

**Principles**
1. The raw file is never modified. Each cleaning stage writes a new versioned file and logs its operations.
2. Prefer **explicit, rule-based corrections** with recorded rationale over silent automatic fixes.
3. Do not delete outliers automatically. Do not impute the target for supervised training.

| Problem | Strategy |
|---|---|
| Numerical missing values (features) | Median imputation within peer groups (education level × ownership), **fitted inside the ML pipeline on training folds**, plus a binary missing indicator for columns with > 2% missingness. Where the pattern is MAR (budget missing more often for private schools), the indicator lets the model account for it. Sensitivity check: compare with complete-case results. |
| Categorical missing values | Recover from redundant fields first (county from the sub-county prefix; urban/rural from geographical_location). Otherwise use an explicit "Unknown" category. |
| Target missing values | Rows with a missing `mean_exam_score` (and therefore a missing label) are **excluded** from training and evaluation. They can still receive predictions. Reason: imputing the target fabricates outcomes and biases evaluation. |
| Structural missing values | `previous_year_mean_score` and `enrollment_growth_rate` for new schools: keep as NaN, add an `is_new_school` indicator, and impute inside the pipeline only when the feature is used. |
| Duplicates | Remove exact duplicates. For key conflicts, keep the copy consistent with its component totals (e.g., `total_teachers = trained_teachers + untrained_teachers`), then the most complete copy, and log the conflicting values. Do **not** rely on file order: in the synthetic raw file the inserted conflicting copy comes first in 102 of 200 cases. |
| Type correction | Strip "KES", "%", thousands separators and padding; tokens ("N/A", "unknown", "-", "?", "nil", "not reported") and sentinels (−999, 9999) become NaN; cast to the schema type. |
| Invalid values | Negative counts, zero teachers or classrooms, scores outside [0, 100] and availability > 100 → NaN (with a log entry). No guessing. |
| Outlier investigation | Flag with IQR (1.5×) and robust z (MAD > 3.5) **within groups and on log scales**. Use panel context: a value about 10× or 1000× the school's other years is a likely entry error, so correct it when unambiguous, otherwise set it to NaN. Genuine extremes are kept. Winsorisation is only a modelling choice, documented separately. |
| Standardisation | Trim, case-fold, map synonyms and misspellings to canonical labels with an explicit mapping table; Yes/No normalisation. |
| Consistency | Recompute totals and all derived indicators from components; resolve flag conflicts (NaN when undeterminable); make static attributes per school consistent (modal value). |
| Cleaning logs | Each step records: step id, description, columns, rule and parameters, rows affected, before/after counts. |
| Preservation | Raw CSV read-only, with its SHA-256 recorded; cleaned outputs are versioned (`cleaned_v1.parquet`, …). |

**Cleaning evaluation (RQ5).** After cleaning, compare with the reference dataset and the injection log: detection rate per issue type, the percentage of corrupted cells restored, and residual inconsistencies. Then train the same model on (a) minimally parsed raw data, (b) cleaned data and (c) reference data to quantify the effect of data quality on model reliability.

## 8.3 Exploratory data analysis

| Analysis | Recommended visualisation |
|---|---|
| Score distribution (overall, by level and year) | Histogram + KDE; box plots by level and year |
| Resource distributions (PTR, TPR, PPC, funding per pupil, infrastructure score) | Histograms (log for funding); violin plots by ownership |
| Pupil–teacher ratio analysis | Box plots by level × ownership; share of schools above 40 (synthetic benchmark) |
| Textbook availability | Histogram of TPR; % of schools below 0.5 and below 1.0 |
| Infrastructure | Stacked bars of facility availability (electricity, water, sanitation, internet, library, labs) by region and urban/rural |
| Funding | Box plots of log funding per pupil by ownership and level; Lorenz curve and Gini coefficient of funding per pupil |
| Geographic comparisons | County and region ranked bar charts with 95% CIs; optional choropleth |
| School type and ownership comparisons | Grouped bar charts and box plots |
| Urban/rural comparisons | Paired box plots; difference in medians with bootstrap CIs |
| Correlation analysis | Spearman heatmap (robust to skew); scatter plots of the key resources vs score with LOWESS |
| Missing-value visualisation | Bar chart of % missing; missingness matrix (sample of rows) |
| Outlier visualisation | Box plots on log scales; scatter of a value vs the same school's median across years |
| Trends | Line charts of median indicators by year and group |
| Statistical summaries | Descriptive tables; Kruskal–Wallis or Mann–Whitney tests with effect sizes (ε², rank-biserial) for group differences |

**Disparity metrics (RQ1):** P90/P10 ratio, coefficient of variation, Gini (funding), between-group median gaps with bootstrap CIs.

## 8.4 Feature engineering
Summary: PTR, TPR, pupils per classroom, funding per pupil (log), trained-teacher ratio, infrastructure score, resource availability score, plus shares and indicators. Each feature has a formula, a timing assumption and a leakage assessment. Details: [FEATURE_ENGINEERING_PLAN.md](FEATURE_ENGINEERING_PLAN.md).

## 8.5 Linear Regression
Objective: predict and explain `mean_exam_score` from resource and context features. Metrics: MAE, RMSE, R². Diagnostics: residuals, multicollinearity (VIF), linearity, heteroscedasticity. Details: [MODELING_PLAN.md §1](MODELING_PLAN.md#1-linear-regression).

## 8.6 Logistic Regression
Objective: estimate the probability that a school is in the bottom quartile of its year × level cohort. Metrics: accuracy, precision, recall, F1, ROC-AUC, PR-AUC, confusion matrix. Threshold chosen on validation folds to reach target recall. Details: [MODELING_PLAN.md §2](MODELING_PLAN.md#2-logistic-regression).

## 8.7 Model comparison and evaluation
Baselines, group and temporal CV, confidence intervals, subgroup error analysis. Details: [MODEL_EVALUATION_PLAN.md](MODEL_EVALUATION_PLAN.md).

## 8.8 Explainability

| Approach | Use | Caveats |
|---|---|---|
| Linear Regression coefficients (standardised inputs) | Global importance and direction: "1 SD higher PTR is associated with β points lower predicted score, holding other features constant" | Associational; sensitive to collinearity; depends on scaling |
| Unstandardised coefficients | Interpretation in natural units | Not comparable across features |
| Logistic Regression coefficients and odds ratios | exp(β) = multiplicative change in the odds of underperformance per unit or SD | Odds ratios are not risk ratios; conditional on the other features |
| Local contributions | β_j × (x_ij − mean_j) per school: why *this* school has its prediction | Exact for linear models; same associational caveat |
| Permutation importance | Model-agnostic check of global importance | Misleading with correlated features |
| SHAP | Unnecessary for linear models: linear SHAP values equal the local contributions above under independence assumptions (Lundberg & Lee, 2017). Use only if a non-linear comparison model is added. | Cost, and the risk of an aura of false precision |

**Correlation ≠ causation.** Coefficients describe associations in observational-type (here, synthetic) data. Confounders such as the unobserved school-quality factor, reverse causality (high performers may attract resources) and selection make causal interpretation invalid without a causal design (Shmueli, 2010). The UI and reports must state this next to every coefficient display.

## 8.9 Analytical outputs

| Output | Content | Consumer |
|---|---|---|
| Predicted performance | Predicted score, actual, residual, extrapolation flag | Analysts, viewers |
| Underperformance probability | Probability (0–1) with the model's threshold | Planners |
| Underperformance classification | "Flagged for review" or "not flagged" at the documented threshold; top contributing features | Planners |
| Resource disparity summaries | P90/P10, CV, Gini, group gaps per indicator | Administrators |
| School comparisons | Indicator table, peer-median comparison, trends | School administrators |
| County-level summaries | Medians, IQRs and counts per county and region; % flagged | County stakeholders |
| Infrastructure analysis | Facility coverage rates by group (SDG 4.a.1 dimensions) | Planners |
| Analytical reports | PDF: data quality, model evaluation, comparison, analysis summary, each with limitations and the synthetic declaration | All |

## References
- Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.
- Lundberg, S. M., & Lee, S.-I. (2017). A unified approach to interpreting model predictions. In *Advances in Neural Information Processing Systems 30* (pp. 4765–4774). Curran Associates.
- Shmueli, G. (2010). To explain or to predict? *Statistical Science, 25*(3), 289–310. https://doi.org/10.1214/10-STS330
