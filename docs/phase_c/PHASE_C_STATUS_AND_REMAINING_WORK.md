# Phase C: Implementation Status and Remaining Work

**Phase:** C (data science experimentation: cleaning, exploration, feature engineering, linear and logistic regression)
**Branch:** `phase-c/data-science`
**Status recorded at:** commit `ce84645` (2026-12-17)
**Prepared by:** the project author, with AI-assisted preparation.

> **Synthetic data.** Every result below comes from the project's synthetic dataset. It uses real Kenyan county names for context, but no value is a Kenyan statistic. The results describe the generator, not Kenyan schools. All associations are predictive, not causal.

**Sources of evidence**

1. The repository: notebooks, exports, shared modules, tests and git history on this branch.
2. **The Phase C final data science audit.** It was carried out in the working session on 2026-12-17. It re-executed every notebook, checked the funding corrections and the target, and bootstrapped the subgroup metrics.
   - **The audit report is not stored in the repository.** It exists only in that session's record.
   - Results marked *audit* below were recomputed during the audit and are not in any committed output.
   - Results marked *reported* come from committed notebook outputs or exports. Where the audit reproduced them, this is stated.

**Status vocabulary.** Each work item has four separate statuses:

| Status | Meaning |
|---|---|
| **Implemented** | The work exists in the repository. |
| **Tested** | It is covered by automated tests, or by in-notebook assertions where stated. |
| **Independently reviewed** | The Phase C audit checked it. This was an AI-assisted review, not a review by the supervisor or examiners. |
| **Approved** | The supervisor has given explicit approval. **No Phase C item has recorded supervisor approval.** |

---

## A. Project overview

| Item | Description |
|---|---|
| **Title** | School-Level Performance and Resource Allocation Analytics System |
| **Research problem** | Resource-allocation decisions in schools are often made without systematic, reproducible analysis of how resources relate to performance. Schools that may need attention are identified late or inconsistently. |
| **General objective** | Develop and evaluate a web-based decision-support system that analyses school-level data to (a) predict mean examination performance and (b) flag schools at risk of underperformance, for human review. |
| **Specific objectives** | SO1–SO6 and research questions RQ1–RQ6, as defined in [RESEARCH_QUESTIONS_AND_OBJECTIVES.md](../../pre_development/02_research/RESEARCH_QUESTIONS_AND_OBJECTIVES.md). |
| **Intended users** | Primary: education data analysts and planning officers. Secondary: school administrators and decision-makers. Governance: the supervisor and examiners. |
| **Data** | 100,000 synthetic school-year records from 11,081 schools, with deliberately injected quality problems and a verification-only reference copy. Not Kenyan government, ministry, county, school or examination data. |
| **Regression objective** | Predict a school-year's mean examination score (Linear Regression). |
| **Classification objective** | Flag school-years in the lowest quarter of comparable schools, by year and level (Logistic Regression), for human review. |
| **SDG relationship** | SDG 4 (Quality Education): targets 4.1, 4.5, 4.a (indicator 4.a.1) and 4.c (indicator 4.c.1). The system supports resource-allocation decisions; it never automates them. |

---

## B. Repository and history

### B.1 Repository state

| Item | Value |
|---|---|
| Working branch | `phase-c/data-science` |
| HEAD before this document | `ce84645c2095db18c086da0af06c51bc160042a1` |
| Remote | `origin` → `https://github.com/Hashim-baya/4th_Year_Project.git` |
| Remote branches before this push | `origin/main` (`96e3196`, merge of PR #1) and `origin/pre-development` |
| Upstream for this branch | None before this push. **Every Phase C commit listed below existed only locally.** |
| Local `main` | `49bdcab` ("first commit"). It is 22 commits behind `origin/main` and was not changed during Phase C. |
| Amended or rewritten commits | None |

### B.2 Commits on this branch that are not on any remote

These commits are listed oldest first. Commits not in the Phase C sequence are noted.

| Commit | Message | Content |
|---|---|---|
| `d97ea0f` | analysis: add initial dataset understanding notebook | Notebook 01 |
| `ba0ffb4`, `a303821`, `b81311c`, `97f47c7` | docs: … | Pre-development academic submission documents. Not Phase C, but they are local only. |
| `348e9b7` | Data Understanding | A one-line change to Notebook 01 plus 16 pre-development build-log files. **Mixed scope**, with a non-descriptive message. |
| `aca1164` | analysis: add data cleaning notebook | Notebook 02. This commit is a merge of `origin/main`. |
| `260d1d1` | analysis: finalize cleaning decisions and export cleaned dataset to parquet | Notebook 02 finalised; `cleaned_v1` exported as Parquet |
| `067dab4` | analysis: add exploratory data analysis notebook | Notebook 03 |
| `701d640` | data: correct confirmed funding unit errors in cleaned v2 | Notebook 02b; `cleaned_v2` |
| `1eb5cd8` | analysis: address notebook 03 review findings | Notebook 03 revisions |
| `c2191ab` | analysis: add feature engineering notebook | Notebook 04; features, dictionary, feature sets, split, cut-offs |
| `771b044` | analysis: add linear regression modelling notebook | Notebook 05; [src/feature_engineering.py](../../src/feature_engineering.py); tests |
| `ce84645` | analysis: add logistic regression modelling notebook | Notebook 06; [src/modelling.py](../../src/modelling.py); tests |

### B.3 Notebook execution order

Run the notebooks from the `notebooks/` folder, in this order:

| # | Notebook | Main outputs (in `work/`) | Audit re-run |
|---|---|---|---|
| 01 | [01_data_understanding.ipynb](../../notebooks/01_data_understanding.ipynb) | None (read-only profiling) | Not re-run (no exports) |
| 02 | [02_data_cleaning.ipynb](../../notebooks/02_data_cleaning.ipynb) | `cleaned_v1.*`, cleaning logs, `label_changes_v1.csv`, `duplicate_resolution_v1.csv`, `cleaning_exceptions_v1.csv` | 83 s. Content identical; one stdout chunk boundary differs. |
| 02b | [02b_funding_unit_corrections.ipynb](../../notebooks/02b_funding_unit_corrections.ipynb) | `cleaned_v2.*`, `funding_corrections_v2.csv` | 23 s, identical |
| 03 | [03_exploratory_analysis.ipynb](../../notebooks/03_exploratory_analysis.ipynb) | Figures only | 102 s, identical (13 figures) |
| 04 | [04_feature_engineering.ipynb](../../notebooks/04_feature_engineering.ipynb) | `features_v1.*`, `feature_dictionary_v1.csv`, `feature_sets_v1.json`, `split_assignment_v1.csv`, `underperformance_cutoffs_v1.csv` | 36 s, identical (3 figures) |
| 05 | [05_linear_regression.ipynb](../../notebooks/05_linear_regression.ipynb) | `regression_results_v1.json`, `regression_coefficients_v1.csv` | 207 s, identical (8 figures) |
| 06 | [06_logistic_regression.ipynb](../../notebooks/06_logistic_regression.ipynb) | `classification_results_v1.json`, `classification_coefficients_v1.csv` | 351 s, identical (7 figures) |

[notebooks/README.md](../../notebooks/README.md) records the run instructions and export checksums. Package versions are pinned in [notebooks/requirements.txt](../../notebooks/requirements.txt): Python 3.15.2, pandas 3.1.1, numpy 2.5.5, scikit-learn 1.9.1, statsmodels 0.15.0.

### B.4 Shared modules, tests and outputs

| Item | Content |
|---|---|
| [src/feature_engineering.py](../../src/feature_engineering.py) | Feature construction; `DESIGN_KEYS`, `RESOURCE_PARTS`, `sensitivity_variants()` (11 variants) and `variant_model_frame()` |
| [src/modelling.py](../../src/modelling.py) | Fold handling, cross-validation, nested and grid CV, metrics, `policy_threshold`, `threshold_curve`, calibration (`reliability_table`, `calibration_slope_intercept`), baselines (`GroupMeanRegressor`, `GroupPrevalenceClassifier`), `SchoolBootstrap`, `percentile_ci`, `subgroup_regression_table` |
| [tests/](../../tests/) | `test_feature_engineering.py` and `test_modelling.py`: 31 `unittest` tests. Run with `python -m unittest discover -s tests`. All 31 pass (re-run on 2026-12-17). |
| Checksums | The audit re-executed Notebooks 02–06 into separate copies. All 54 checksummed files in `work/`, `dataset/` and the notebooks were unchanged. |

---

## C. Implemented work by phase

"Tested" includes in-notebook assertions only where the table says so.

| Work item | Implemented | Tested | Independently reviewed | Approved |
|---|---|---|---|---|
| **Data understanding** (Notebook 01): profiling of the 100,000 raw records | Yes | No automated tests (read-only notebook) | Yes (audit) | No |
| **Data cleaning** (Notebook 02): agreement with the reference rose from 98.10% to 99.31% of cells; 191 wrong cells remain; 194 of 200 duplicate groups resolved, 6 logged as exceptions; 55 label changes logged; 1,600 rows left unlabelled | Yes | In-notebook assertions; verified against the reference copy | Yes: reproducible and consistent | No. Cleaning Decisions 1–2 are recorded as approved in the notebook, but no signed record is in the repository. |
| **Funding unit corrections** (Notebook 02b, `cleaned_v2`): 5 cells in 2 records | Yes | In-notebook assertions | Yes: the evidence supports both corrections (see below) | **No: `reviewer_approval_status = pending`** |
| **Exploratory analysis** (Notebook 03, with review fixes in `1eb5cd8`) | Yes | Not applicable (descriptive) | Yes | No |
| **Feature engineering** (Notebook 04, `src/feature_engineering.py`): region encoding, centred funding, school-grouped `cv_fold`, `county_fold`, 80/20 school-level hold-out, 20 frozen cut-offs | Yes | Yes (`tests/test_feature_engineering.py`) | Yes: leakage-safe; all 20 cut-offs verified | No |
| **Linear regression** (Notebook 05): OLS with Ridge and Lasso comparison, baselines, county-held-out CV, sensitivity variants, diagnostics | Yes | Partly: shared functions are tested, notebook results are not | Yes: reproduced exactly | No |
| **Logistic regression** (Notebook 06): L2 logistic model, nested tuning, the threshold policy, calibration, bootstrap CIs, county-held-out CV, subgroup analysis | Yes | Partly: `threshold_curve`, `reliability_table` and `subgroup_regression_table` have no tests | Yes: reproduced exactly. One major and several minor issues found (section E). | No |
| **Testing and reproducibility**: pinned requirements, 31 tests, export checksums, full re-execution | Yes | Yes | Yes | Not applicable |

**Funding correction evidence (audit).**

- Exactly 5 cells differ between `cleaned_v1` and `cleaned_v2`, and they match `funding_corrections_v2.csv`:
  - REC-0033773: budget 2,700.3 → 2,700,300; funding per pupil 7.28 → 7,278.44; expenditure blank → 2,411,400.
  - REC-0069366: budget 1,168,200,000 → 1,168,200; funding per pupil 3,165,853.66 → 3,165.85.
- Rule V2-R1 is derived from the raw data (raw funding per pupil × enrolment). Re-applied to all 97,798 eligible rows, it selects only these two records.
- The corrected values equal the reference copy. All 160 injected budget unit errors are now resolved: 158 equal the reference and 2 are blank.
- Funding per pupil equals round(budget / enrolment, 2) on every row. No expenditure exceeds its budget.

**Target evidence (audit).**

- All 20 cut-offs reproduce with numpy's linear quantile, and the comparison is strict "<". The 35 rows exactly at a cut-off are all labelled 0.
- The 1,600 missing labels occur exactly where the score is missing. Prevalence is 24.99%.
- Labels are identical across `cleaned_v1`, `cleaned_v2` and `features_v1`.

---

## D. Verified results

Values are *reported* in the committed outputs and were *reproduced* exactly by the audit's re-execution, except where marked *audit only*.

### D.1 Linear regression (Notebook 05, `regression_results_v1.json`)

| Measure | Value |
|---|---|
| Selected model | OLS. Ridge (α = 10) and Lasso (α = 0.001) gave the same CV MAE, 5.506. |
| School-grouped 5-fold CV | MAE 5.507 ± 0.046; R² 0.650 |
| **Hold-out test (OLS)** | **MAE 5.50** (5.4996); RMSE 6.874; **R² 0.657** |
| Baseline: training mean | MAE 9.425 |
| **Baseline: level × ownership mean** | **MAE 8.33** (8.329); R² 0.210 |
| **County-held-out CV** | **MAE ≈ 5.66** (5.655 ± 0.152); R² 0.621 |
| Sensitivity: county instead of region | MAE −0.240 (better, at the cost of county-level parameters) |
| Sensitivity: Option A funding | MAE +0.163 |
| Diagnostics | Maximum VIF 3.55. Residuals: mean −0.17, SD 6.87, skew 0.02, excess kurtosis −0.04. |

The test set contains 2,213 schools with scored rows; development contains 8,858.

### D.2 Logistic regression (Notebook 06, `classification_results_v1.json`)

**Selected model.** L2 penalty, C = 1, unweighted. The tuning surface was flat: 14 of 16 configurations reached a CV PR-AUC of 0.745.

**Threshold rule.** The threshold is the *highest* threshold that achieves recall ≥ 0.80.

- It is computed by `ml.policy_threshold` as the k-th highest positive-class probability, where k = ⌈0.8 · n_pos⌉.
- It is set on pooled out-of-fold **development** predictions only, and frozen before the test set is scored.
- Frozen threshold: **0.264663**. Per-fold thresholds ranged from 0.260 to 0.270.

**Cross-validation (development).**

| Metric | Value |
|---|---|
| ROC-AUC | 0.894 ± 0.007 |
| PR-AUC | 0.745 ± 0.018 |
| Brier score | 0.110 |
| Recall | 0.798 |
| Precision | 0.586 |

**Hold-out test (school-cluster bootstrap, 1,000 replicates).**

| Metric | Value (95% CI) |
|---|---|
| ROC-AUC | **0.896** (0.887–0.904) |
| PR-AUC | **0.771** (0.749–0.790) |
| Recall | **0.811** (0.791–0.830) |
| Precision | **0.595** (0.572–0.618) |
| Brier score | **0.109** (0.104–0.114) |
| Specificity / F1 / balanced accuracy | 0.808 / 0.686 / 0.810 |
| PR-AUC gain over the prevalence baseline | +0.469 (0.450–0.487) |
| Calibration | Slope 1.033; calibration-in-the-large 0.035; Brier skill score 0.43 |

**County-held-out CV.**

| Metric | Mean ± SD | Fold range |
|---|---|---|
| ROC-AUC | 0.890 ± 0.011 | — |
| PR-AUC | 0.732 ± 0.046 | — |
| Recall | 0.794 ± 0.062 | 0.69–0.84 |
| Precision | 0.570 ± 0.079 | 0.44–0.63 |

The calibration slope under county-held-out CV is 0.944.

**Sensitivity.** Using county instead of region improves PR-AUC by +0.022. Option A funding changes it by −0.006.

**Threshold uncertainty (audit only).** The bootstrap interval for the threshold is 0.254–0.276. Across that interval, test recall stays between 0.801 and 0.819.

### D.3 Subgroup recall at the frozen threshold (test set)

The recall values are *reported* in Notebook 06. The confidence intervals and gaps are *audit only*.

| Subgroup | Recall | 95% CI (audit) | Notes |
|---|---|---|---|
| **Private** | **0.358** | 0.21–0.50 | 389 schools; 151 underperforming school-years |
| **Public** | **0.825** | — | 1,824 schools |
| **Urban centre** | **0.597** | 0.50–0.69 | — |
| **Peri-urban** | **0.599** | 0.47–0.70 | — |
| **Nairobi** | **0.250** | 0.05–0.39 | 44 schools; 32 underperforming school-years |

Gaps (audit):

- Private − Public: −0.47 (−0.61 to −0.34).
- Urban − other locations: −0.24 (−0.32 to −0.17).

Calibration within subgroups is adequate everywhere except Coast, where calibration-in-the-large is +0.028 (0.005–0.052).

> **Major limitation.** The overall recall of 0.81 hides large shortfalls. The model finds about one in three underperforming **private** school-years and one in four in **Nairobi**. Groups with high average scores are under-flagged by a single shared threshold.
>
> The classifier is therefore **not approved for unsupervised screening, nor for any claim of equitable screening across subgroups.** At most, it may be used as one input to human review, with these limitations disclosed.

**No causal claims.** Coefficients and associations describe patterns in synthetic data under the generator's assumptions. They do not show that changing a resource would change performance.

---

## E. Outstanding work

| # | Item | Current status | Required action | Priority | Blocks academic submission? |
|---|---|---|---|---|---|
| 1 | Reviewer approval of the five `cleaned_v2` funding corrections | Evidence supports both records (audit); `reviewer_approval_status = pending` | The supervisor or reviewer decides, and the decision is recorded in `funding_corrections_v2.csv` and Notebook 02b | High | **Yes**: the results depend on `cleaned_v2` |
| 2 | [MODELING_PLAN.md](../../pre_development/07_data_science/MODELING_PLAN.md) line 54 says "lowest threshold" | Contradicts the implemented and correct rule | Change to "the highest threshold that achieves recall ≥ 0.80" | High | **Yes**: the plan and the method disagree |
| 3 | Subgroup CIs and threshold uncertainty in Notebook 06 | Computed by the audit only; not in the notebook | Add school-cluster bootstrap CIs for subgroup recall and gaps, and the threshold interval | High | **Yes**: the major limitation needs reported uncertainty |
| 4 | Three wording errors in Notebook 06 | Present | (a) Correct "the generator's missingness may carry information": the missingness is MCAR. (b) Remove or support the unsupported subgroup-calibration claim. (c) Change the 0.95 AUC trigger to the plan's AUC > 0.97. | Medium | Yes (factual accuracy) |
| 5 | ROC curve | Missing; [MODEL_EVALUATION_PLAN.md](../../pre_development/07_data_science/MODEL_EVALUATION_PLAN.md) §10 requires an ROC plot | Add a test-set ROC plot to Notebook 06 | Medium | Yes (a planned deliverable) |
| 6 | Local explanations for 10 sampled schools | Missing from Notebooks 05 and 06; required by MODEL_EVALUATION_PLAN §8 | Add per-school contribution tables for 10 sampled schools | Medium | Yes (a planned deliverable), unless the plan is formally revised |
| 7 | Tests for `threshold_curve`, `reliability_table` and `subgroup_regression_table` | Untested | Add unit tests to `tests/test_modelling.py` | Medium | No, but recommended before review |
| 8 | Shared test-data builder | `test_modelling.py` imports `toy_frame` from `test_feature_engineering.py` | Move it to a shared helper such as `tests/_fixtures.py`, or document the dependency | Low | No |
| 9 | Threshold bootstrap interval 0.254–0.276 | Audit only | Report it in Notebook 06 (part of item 3) with the resulting recall range of 0.801–0.819 | Medium | Covered by item 3 |
| 10 | Subgroup limitations and decision-support restrictions | Partly stated in Notebook 06 | Document them explicitly in Notebook 06, the README and later the report and UI text: no unsupervised use, no equity claim, flags are for human review | High | **Yes** |
| 11 | County-versus-region decision | Region is used in the primary models. County improves MAE by 0.24 and PR-AUC by 0.022. | Record the reasoning (parameter count, unseen-county robustness) as a confirmed decision | Medium | No, once documented |
| 12 | Generalisation to unseen counties | County-held-out recall varies by fold, from 0.69 to 0.84 | State the limit: performance in a county with no training data may be lower and more variable | Medium | Yes (limitation disclosure) |
| 13 | Whether to save the model pipeline | No fitted model is saved | Decide whether to serialise the fitted pipelines with a version and checksum, for the later application phase | Low | No |
| 14 | Three informational documentation issues | Open | (a) Make the docstring wording "t = 0" precise. (b) Note that fold thresholds use in-sample training predictions (mean validation recall 0.798). (c) Note that the cut-offs are computed over all schools, including test schools. | Low | No |

**Further inconsistencies found while preparing this document** (recorded here, not fixed):

- [notebooks/02_data_cleaning.ipynb](../../notebooks/02_data_cleaning.ipynb) also says "the lowest threshold that reaches recall ≥ 0.80". It also says the test set is used once "in notebook 07"; the test set was in fact used in Notebooks 05 and 06.
- [README.md](../../README.md) described the stage as "pre-development finalised… next is Notebook 01". Its stage note was updated together with this document.
- Notebook 02's stdout chunking varies between runs (cosmetic).
- Commit `348e9b7` mixes scopes. It is kept as is: history is not rewritten.

---

## F. Required fixes

**None of these fixes has been implemented.** This document only records them.

### F.1 Documentation and wording fixes

These fixes are needed for accuracy.

| ID | File or module | Existing problem | Required change | Reason | Expected validation | Approval needed? |
|---|---|---|---|---|---|---|
| D1 | `pre_development/07_data_science/MODELING_PLAN.md` (line 54) | Says "choose the lowest threshold that achieves recall ≥ 0.80" | "choose the highest threshold that achieves recall ≥ 0.80" | The lowest such threshold is trivially near 0 (flag everything). The implemented rule is the highest. | Text matches `ml.policy_threshold` and Notebook 06 | Yes: the plan is a supervisor-approved document, so the correction should be acknowledged |
| D2 | `notebooks/02_data_cleaning.ipynb` (markdown only) | Says "lowest threshold"; says the test set is used "in notebook 07" | Highest threshold; the test set is used in Notebooks 05 and 06 | Consistency with the implemented method | Re-execution gives identical exports | No (wording only) |
| D3 | `notebooks/06_logistic_regression.ipynb` (markdown only) | Three wording errors (E4 a–c) | Correct as described in E4 | Factual accuracy | Re-execution gives identical exports | No |
| D4 | Notebook 06 conclusion and `notebooks/README.md` | Subgroup and decision-support restrictions are not stated explicitly enough | Add an explicit limitation statement (E10) | Prevents over-claiming | Reviewer reads the statement | No |
| D5 | Notebooks 05 and 06 (markdown) | County-versus-region reasoning and unseen-county limits are not recorded as decisions (E11, E12) | Add a short decision note | Traceability | Reviewer check | Yes (confirm the decision) |
| D6 | `src/modelling.py` docstrings | Informational issues (E14) | Make the wording precise | Clarity | Tests still pass | No |

### F.2 Methodological and evaluation improvements

These require new computation.

| ID | File or module | Existing problem | Required change | Reason | Expected validation | Approval needed? |
|---|---|---|---|---|---|---|
| M1 | Notebook 06 | No subgroup CIs and no threshold uncertainty (E3, E9) | Add the existing `SchoolBootstrap` to subgroup recall, gaps and the threshold | The major limitation must carry uncertainty | Values match the audit: Private 0.21–0.50; threshold 0.254–0.276 | No (it is in the evaluation plan) |
| M2 | Notebook 06 | No ROC plot (E5) | Add a test ROC curve | MODEL_EVALUATION_PLAN §10 | Area matches ROC-AUC 0.896 | No |
| M3 | Notebooks 05 and 06 | No local explanations (E6) | Coefficient × feature contributions for 10 schools sampled with a fixed seed | MODEL_EVALUATION_PLAN §8 | Contributions sum to each school's prediction or logit | No |
| M4 | `tests/test_modelling.py` | Three functions untested; shared builder dependency (E7, E8) | Add tests and move `toy_frame` to a shared helper | Test coverage | All tests pass | No |
| M5 | Notebook 06 or a later notebook | Subgroup recall gap | *Optional.* Investigate the gap without changing the frozen model, for example by examining score distributions per group | Understanding the limitation | Reported as an analysis | **Yes**: any change to the model, threshold or features needs approval |
| M6 | Later phase | No saved pipeline (E13) | *Optional.* Serialise the fitted pipelines with a version and checksum | Needed by the application phase | Reloaded model reproduces the test metrics | Yes (a scope decision) |

M1–M4 rerun the notebooks. The exports in `work/` should then change only where new outputs are added. Their checksums must be re-recorded in `notebooks/README.md`.

---

## G. Pending approvals and decisions

These are the current positions. "Pending" means no explicit approval has been recorded.

| Decision | Current position | Status |
|---|---|---|
| `cleaned_v2` funding corrections (5 cells, 2 records) | Applied in `cleaned_v2`; the audit found the evidence supports both | **Pending reviewer approval** |
| Threshold rule | Highest threshold with recall ≥ 0.80, on development out-of-fold predictions; frozen at 0.264663 | Implemented; the plan wording still needs correcting (D1) |
| Geography in the primary model | **Region**, not county | Implemented; to be confirmed and documented (D5) |
| Group-specific thresholds | **Not adopted** | Deliberate. Any change needs approval. |
| County effects | **Sensitivity analysis only** | Implemented as a sensitivity variant |
| Deployment or operational use | **Not approved** | No deployment has occurred |
| Alternative targets (bottom 20% and 30%), forecasting, additional algorithms | **Not authorised** | Deferred (section H) |
| Underperformance definition (bottom quartile) | Recorded as supervisor-approved on 2026-12-03 in the pre-development documents | No signed record is in the repository; checklist item 9 of document 12e is still unticked |

---

## H. Work not done or not authorised

The following items were **deliberately deferred**: they were outside the authorised scope of Phase C. They are not failures, and none has been started.

| Item | Status | Note |
|---|---|---|
| Bottom-20% and bottom-30% target sensitivity | Deferred | Listed in MODELING_PLAN as sensitivity analysis. Needs explicit authorisation. |
| Absolute cut-off (score < 40) target | Deferred | As above |
| Forecasting (predicting future years) | Not authorised | Would need a new validation design |
| Additional algorithms (tree ensembles and others) | Not authorised | The project's scope is linear and logistic regression |
| Group-specific thresholds | Not adopted | Raises fairness and policy questions that need supervisor decision |
| Deployment, production integration, application code (front end, back end, API, database) | Not started | Belongs to later phases; requires explicit approval |

---

## I. Recommended next steps

In priority order:

1. **Decide on `cleaned_v2`.** The reviewer approves or rejects the two funding records, and the decision is recorded. If they are rejected, rerun Notebooks 03–06 on `cleaned_v1`.
2. **Documentation fixes D1–D6.** These are wording only; exports must not change.
3. **Tests (M4).**
4. **Evaluation-plan deliverables (M1–M3):** subgroup and threshold CIs, ROC plot, local explanations. Then re-execute the notebooks and re-record the checksums.
5. **Subgroup review.** The supervisor reviews the subgroup recall gap and the stated restrictions on use.
6. **Final academic review** of Phase C as a whole.
7. **Explicit approval before any further modelling or deployment**, including the items in section H.

---

## J. Final assessment

| Question | Answer |
|---|---|
| **Implemented?** | **Yes.** Cleaning, the funding corrections, exploration, feature engineering, linear regression and logistic regression are complete and committed. |
| **Tested?** | **Partly.** 31 unit tests pass, and the notebooks contain assertions. Three modelling functions are untested (E7). |
| **Reproducible?** | **Yes.** All notebooks re-executed without errors and gave identical exports and checksums (Notebook 02 differs only in cosmetic stdout chunking). |
| **Ready for academic review?** | **Yes, subject to the identified corrections.** The high-priority items E1, E2, E3 and E10 should be resolved first. |
| **Fully approved?** | **No.** No Phase C item has recorded supervisor approval, and the `cleaned_v2` corrections are formally pending. |

**Conclusion.** Phase C is ready for academic review, subject to the identified corrections. The subgroup recall gap prevents any claim of equitable screening or of suitability for unsupervised decision support.
