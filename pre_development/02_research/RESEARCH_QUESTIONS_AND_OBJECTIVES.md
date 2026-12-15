# Research Topic, Questions and Objectives

**Status:** approved. The project supervisor approved the project scope, objectives, requirements, synthetic-dataset approach and underperformance definition. The approval was recorded on 2026-12-03 on the author's instruction.

## 1. Research topic refinement

**Primary title (retained):** *School-Level Performance and Resource Allocation Analytics System*

**Evaluation.** The title is academically appropriate. It names the unit of analysis (school level), the two analytic dimensions (performance and resource allocation) and the artefact (an analytics system). Two points could mislead a reader:

1. "Resource allocation" might suggest that the system *allocates* resources. It supports allocation *decisions*.
2. The methods (regression and classification) and the decision-support framing are not visible in the title.

**Decision.** The original title is retained. The supervisor's recorded approval covers the scope and objectives; it does not mention the optional subtitle below. Use the subtitle only if the department requires a more descriptive title:

> *School-Level Performance and Resource Allocation Analytics System: A Regression-Based Decision-Support Platform for Identifying Resource Disparities and Schools at Risk of Underperformance*

## 2. Research questions

| ID | Research question | Measurable via | Linked objective |
|---|---|---|---|
| RQ1 | How are educational resources (teachers, classrooms, learning materials, infrastructure, funding) distributed across schools, and what disparities exist by county/region, urban/rural location, ownership and education level? | Group medians/IQRs, disparity ratios (e.g., 90th/10th percentile), Kruskal–Wallis or ANOVA tests, effect sizes | SO3 |
| RQ2 | Which school-level resource indicators are statistically associated with mean examination performance, and how strongly? | Correlations with confidence intervals; standardised regression coefficients with CIs | SO3, SO4 |
| RQ3 | How accurately can Linear Regression predict school mean examination scores from resource indicators for (a) schools not seen in training and (b) future years of already-observed schools? | MAE, RMSE and R² under GroupKFold and temporal splits, compared with a mean baseline | SO4 |
| RQ4 | How effectively can Logistic Regression identify schools at risk of underperformance (bottom quartile of their year × level cohort)? | Recall, precision, F1, ROC-AUC, PR-AUC, confusion matrix at pre-specified thresholds, compared with a majority/prior baseline | SO5 |
| RQ5 | How do data-quality problems affect the reliability of educational analytics and model results? | Detection and correction rates against the reference dataset; change in model metrics between raw-minimal, cleaned and reference data | SO2 |
| RQ6 | How can a web-based decision-support system make this workflow accessible and usable for education stakeholders while communicating limitations? | Requirements coverage (RTM), acceptance tests passed, task completion rate, SUS score | SO6 |

**Note on synthetic data.** Because development and experimentation use the approved synthetic dataset, answers to RQ1–RQ4 obtained on it demonstrate **methodology and system capability**. They are not empirical findings about Kenyan schools. If real data is obtained (subject to approval), the same pipeline can answer them empirically.

## 3. Research objectives

### 3.1 General objective

To develop and evaluate a web-based decision-support system that analyses school-level educational data to identify resource disparities, predict mean examination performance using Linear Regression, and classify schools at risk of underperformance using Logistic Regression, in support of evidence-based resource planning aligned with SDG 4.

### 3.2 Specific objectives

| ID | Specific objective | Measurable indicator of achievement |
|---|---|---|
| SO1 | To review literature on school resources and performance, educational data mining, and regression-based prediction and risk classification, and to derive a conceptual framework. | A literature review covering the 18 substantive themes (§2.2–2.19) of the [literature framework](LITERATURE_REVIEW_FRAMEWORK.md); a conceptual framework diagram; ≥ 30 verified sources |
| SO2 | To prepare a documented school-level dataset and to design and implement validation and cleaning procedures with an audit trail. | Schema, data dictionary and validator delivered; ≥ 95% of injected issues in the cleanable categories detected; cleaning log reproduces the cleaned dataset |
| SO3 | To analyse resource disparities and resource–performance associations through EDA and statistical testing. | Disparity tables and plots for ≥ 5 resource indicators across ≥ 4 groupings; correlation matrix with CIs |
| SO4 | To develop and evaluate a Linear Regression model that predicts school mean examination score. | MAE, RMSE and R² reported under group and temporal validation; better than the mean baseline; residual diagnostics documented |
| SO5 | To develop and evaluate a Logistic Regression model that classifies schools at risk of underperformance. | Recall, precision, F1, ROC-AUC, PR-AUC and confusion matrix reported; better than the baseline; threshold policy documented |
| SO6 | To design, implement and test a web-based system that integrates dataset management, validation, cleaning, EDA, feature engineering, modelling, prediction, comparison and reporting. | All "Must" requirements implemented; acceptance tests passed; SUS ≥ 68 |

### 3.3 Alignment matrix

| | SO1 | SO2 | SO3 | SO4 | SO5 | SO6 |
|---|---|---|---|---|---|---|
| RQ1 | ● | | ● | | | |
| RQ2 | ● | | ● | ● | | |
| RQ3 | ● | | | ● | | |
| RQ4 | ● | | | | ● | |
| RQ5 | ● | ● | | ○ | ○ | |
| RQ6 | | | | | | ● |

● = primary link, ○ = secondary link.

## 4. Hypotheses (for exploratory testing on real data; illustrative on synthetic data)

- **H1:** Pupil–teacher ratio and pupils per classroom are negatively associated with mean examination score.
- **H2:** Textbook-to-pupil ratio and infrastructure score are positively associated with mean examination score.
- **H3:** A resource-based Logistic Regression model identifies at-risk schools better than chance (ROC-AUC > 0.5, with a 95% CI excluding 0.5).

These are stated as *associational* hypotheses, not causal ones.
