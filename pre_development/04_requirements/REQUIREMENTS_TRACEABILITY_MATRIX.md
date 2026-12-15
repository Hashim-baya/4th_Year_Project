# Requirements Traceability Matrix (RTM)

**Status:** traces the approved SRS v1.1. Verified on 2026-12-03 by a script that expands every requirement range below: all 106 Must and Should requirements appear in at least one row with at least one test case.

Traces: **Specific objective → Research question → Functional requirements → Non-functional requirements → Module → Acceptance criterion → Test cases**.

Test-case IDs refer to [TESTING_AND_QUALITY_ASSURANCE_PLAN.md](../10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md). Objective and RQ IDs refer to [RESEARCH_QUESTIONS_AND_OBJECTIVES.md](../02_research/RESEARCH_QUESTIONS_AND_OBJECTIVES.md).

## 1. Forward traceability (objective → test)

| # | Obj. | RQ | Functional requirements | NFRs | Module | Acceptance criterion | Tests |
|---|---|---|---|---|---|---|---|
| 1 | SO2 | RQ5 | FR-DM-01, 02 | NFR-PERF-01, SEC-02 | Dataset management | A valid 100k-row CSV uploads in ≤ 15 s; invalid files are rejected with a specific message | TC-DM-01, TC-DM-02, TC-SEC-03, TC-PERF-01 |
| 2 | SO2 | RQ5 | FR-DM-03, 04, 05, 06, 09 | NFR-USE-01 | Dataset management | Inspection shows correct dimensions and types; metadata includes the SHA-256 hash; uploaded column names can be mapped to the canonical schema | TC-DM-03, TC-DM-04, TC-DM-06 |
| 3 | SO2 | RQ5 | FR-DM-07, 08, FR-DC-11 | NFR-INT-01, REL-01 | Dataset management | The original version is unchanged after cleaning; lineage is recorded; revert works | TC-DM-05, TC-DC-07 |
| 4 | SO2 | RQ5 | FR-DV-01, 02, 03 | NFR-PERF-02 | Validation | On the synthetic raw file: 800 exact duplicates and 1,000 repeated record IDs detected; missing counts match pandas | TC-DV-01, TC-DV-02, TC-DV-03, TC-PERF-02 |
| 5 | SO2 | RQ5 | FR-DV-04, 05, 07 | NFR-PERF-02 | Validation | All injected `text_in_numeric`, `thousands_separator`, `currency_prefix`, `percent_suffix`, `sentinel_value`, `negative_value`, `impossible_zero`, `out_of_range`, `identifier_format`, `year_format` cells are flagged (verified against the injection log) | TC-DV-04, TC-DV-05, TC-DV-06 |
| 6 | SO2 | RQ5 | FR-DV-06 | — | Validation | All non-canonical categorical values flagged, with ≥ 95% given a correct suggested mapping | TC-DV-07 |
| 7 | SO2 | RQ5 | FR-DV-08 | — | Validation | Injected 10× enrollment and 1000× budget errors appear in the outlier list; no data is modified | TC-DV-08 |
| 8 | SO2 | RQ5 | FR-DV-09, 10, 11 | NFR-INT-01 | Validation | Each injected logical inconsistency type is detected (counts as in `validation_report.md`) | TC-DV-09, TC-DV-10 |
| 9 | SO2 | RQ5 | FR-DV-12, 13, FR-RP-01 | NFR-AUD-01 | Validation / Reporting | Report lists every check with severity, counts and samples; exports as CSV and PDF | TC-DV-11, TC-RP-01 |
| 10 | SO2 | RQ5 | FR-DC-01 | — | Cleaning | Imputation is applied only to the chosen columns; rows with a missing target are excluded from training sets | TC-DC-01, TC-MT-07 |
| 11 | SO2 | RQ5 | FR-DC-02 | — | Cleaning | After de-duplication there are 0 exact duplicates and 0 duplicate keys; the conflict-resolution rule and the discarded values are logged | TC-DC-02 |
| 12 | SO2 | RQ5 | FR-DC-03, 04, 05 | NFR-INT-01 | Cleaning | Cleaned values equal reference values for ≥ 99% of cells affected by format, categorical, binary and identifier injections | TC-DC-03, TC-DC-04, TC-DC-05 |
| 13 | SO2 | RQ5 | FR-DC-06, 07 | — | Cleaning | Outliers are never deleted automatically; the chosen action and reason are logged | TC-DC-06 |
| 14 | SO2 | RQ5 | FR-DC-08, 09, 10 | NFR-AUD-01 | Cleaning | Preview counts equal applied counts; log entries contain all fields; the before/after view is correct | TC-DC-07, TC-DC-08 |
| 15 | SO3 | RQ1, RQ2 | FR-EDA-01, 02, 03 | NFR-PERF-03 | EDA | Statistics match independent pandas computations to 1e-9 | TC-EDA-01, TC-EDA-02, TC-PERF-03 |
| 16 | SO3 | RQ2 | FR-EDA-04, 05 | NFR-ACC-01 | EDA | Correlation matrix matches pandas; each chart has a table alternative | TC-EDA-03, TC-ACC-01 |
| 17 | SO3 | RQ1 | FR-EDA-06, 07, 08, 09, 10 | NFR-PERF-03 | EDA | Group, geographic and disparity metrics are correct for test fixtures; filters respond in ≤ 2 s; charts export as PNG/SVG and can be added to a report | TC-EDA-04, TC-EDA-05, TC-EDA-06 |
| 18 | SO3, SO4 | RQ2, RQ3 | FR-FE-01 … 07, 10 | NFR-INT-01 | Feature engineering | Computed features equal the reference values (tolerance 0.01); zero denominators give null and a warning | TC-FE-01 … TC-FE-05 |
| 19 | SO4, SO5 | RQ3, RQ4 | FR-FE-08, 09, FR-MT-03 | NFR-EXP-01 | Feature engineering / Training | Selecting a target-derived feature is blocked; the registry shows timing and leakage flags | TC-FE-06, TC-MT-03 |
| 20 | SO4 | RQ3 | FR-MT-01, 04, 05, 06, 08 | NFR-PERF-04, REP-01 | Model training | Group-split LR trains in ≤ 60 s and beats the mean baseline; no school_id appears in both train and test | TC-MT-01, TC-MT-04, TC-MT-05, TC-PERF-04 |
| 21 | SO5 | RQ4 | FR-MT-02, 04, 05, 06, 08 | NFR-PERF-04 | Model training | Logistic Regression ROC-AUC exceeds the prior baseline; class weighting is applied when selected | TC-MT-02, TC-MT-04 |
| 22 | SO4, SO5 | RQ3, RQ4 | FR-MT-07, 09, 10, 11, 12, 13 | NFR-REP-01, AUD-01 | Model training / Evaluation | Metrics match sklearn on fixtures; re-training reproduces metrics exactly; metadata complete; training runs as a background job with visible status | TC-MT-06, TC-MT-08, TC-MT-09 |
| 23 | SO4 | RQ3 | FR-PR-01, 02, 03, 04, 06, 07 | NFR-PERF-05, EXP-01 | Prediction | Batch predictions for 100k rows in ≤ 10 s; single-school what-if prediction from a form; the limitations notice is always visible; extrapolation warning shown | TC-PR-01 … TC-PR-05, TC-PERF-05 |
| 24 | SO5 | RQ4 | FR-CL-01, 02, 03 | NFR-EXP-01 | Classification | Probabilities lie in [0, 1]; changing the threshold updates the confusion matrix correctly | TC-CL-01, TC-CL-02, TC-CL-03 |
| 25 | SO5 | RQ4 | FR-CL-04, 05, 06 | NFR-EXP-01 | Classification | Contributions sum to the logit minus the intercept; subgroup metrics are computed | TC-CL-04, TC-CL-05 |
| 26 | SO6 | RQ1, RQ6 | FR-CP-01 … 06 | NFR-USE-01 | Comparison | Comparison of 2–10 schools renders correct values; peer medians are correct | TC-CP-01, TC-CP-02, TC-CP-03 |
| 27 | SO6 | RQ6 | FR-RP-02 … 09 | NFR-COMP-01, AUD-01 | Reporting | PDFs include versions, timestamp, disclaimer and limitations; CSV exports are injection-safe | TC-RP-01 … TC-RP-04, TC-SEC-06 |
| 28 | SO6 | RQ1, RQ6 | FR-DB-01 … 08 | NFR-PERF-03 | Dashboard | Dashboard KPIs equal values computed independently from the active version | TC-DB-01, TC-DB-02 |
| 29 | SO6 | RQ6 | FR-UA-01 … 05 | NFR-SEC-01, 03, AUD-01 | Users & admin | Unauthorised role access returns 403; passwords are hashed; audit entries are recorded | TC-UA-01 … TC-UA-05, TC-SEC-01, TC-SEC-02 |
| 30 | SO6 | RQ6 | (all) | NFR-USE-01, ACC-01 | Whole system | SUS ≥ 68; task completion ≥ 90%; 0 serious axe issues | TC-USE-01, TC-USE-02, TC-ACC-01 |
| 31 | SO6 | RQ6 | (all) | NFR-SEC-02, 03, PRIV-01, 02 | Whole system | 0 High/Critical findings in the ZAP and dependency scans; PII columns rejected | TC-SEC-03 … TC-SEC-08 |
| 32 | SO6 | RQ6 | Workflow (UC-01 → UC-13) | NFR-REL-01 | Whole system | End-to-end scenario completes on the synthetic raw dataset | TC-E2E-01, TC-E2E-02, TC-E2E-03 |
| 33 | SO1 | all | — (documentation) | — | Research | Literature review with ≥ 30 verified sources; conceptual framework | Supervisor review |

## 2. Backward traceability (requirement → objective) coverage check

| Module | FR count | Traced to an objective | Traced to ≥ 1 test |
|---|---|---|---|
| DM | 10 | 10 | 9 (FR-DM-10 "Could": test when implemented) |
| DV | 13 | 13 | 13 |
| DC | 12 | 12 | 11 (FR-DC-12 "Could") |
| EDA | 11 | 11 | 10 (FR-EDA-11 "Could") |
| FE | 10 | 10 | 10 |
| MT | 13 | 13 | 13 |
| PR | 7 | 7 | 6 (FR-PR-05 "Could") |
| CL | 6 | 6 | 6 |
| CP | 6 | 6 | 6 |
| RP | 9 | 9 | 9 |
| DB | 8 | 8 | 8 |
| UA | 6 | 6 | 5 (FR-UA-06 "Could") |

Every "Must" and "Should" requirement traces to at least one objective and one test. "Could" requirements receive tests only if they are implemented.

## 3. Maintenance rule

Any change to a requirement ID, objective or test ID must update this matrix in the same commit. During implementation, the RTM gains a "Status / evidence" column that links to test reports.
