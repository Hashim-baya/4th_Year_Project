# Testing and Quality Assurance Plan

Application tests are **not implemented** in this phase. This plan defines the strategy, levels, tools, environments, entry and exit criteria, and sample test cases traced to requirements in the [RTM](../04_requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md).

## 1. Strategy and test levels

| Level | Scope | Tools | Owner / when |
|---|---|---|---|
| Unit | Analytics core (checks, cleaning ops, features, metrics), service functions, React components | pytest, hypothesis (property tests), Vitest + React Testing Library | Developer, continuous (TDD for the analytics core) |
| Integration | Services with PostgreSQL and the file store; job runner | pytest + testcontainers (PostgreSQL) or Docker Compose | Each module completion |
| API | Contract, status codes, validation, authorisation | pytest + httpx / FastAPI TestClient; schemathesis against OpenAPI | Each endpoint |
| Data validation | Validator detects injected issues; no false positives on the reference dataset | pytest with the synthetic raw/reference/log as fixtures | Phase D |
| Data cleaning | Operations restore reference values; logs correct; original immutable | pytest | Phase D |
| Feature engineering | Formulas equal reference values; zero denominators handled | pytest + hypothesis | Phase D |
| Machine learning | Pipeline correctness, leakage guards, reproducibility, metric correctness, sanity thresholds | pytest; sklearn utilities | Phase D |
| Model evaluation | Metrics vs sklearn on fixtures; group-split disjointness; baselines | pytest | Phase D |
| Front end | Component behaviour, forms, states (empty, error, loading) | Vitest, RTL, MSW (mock API) | Phase F |
| End-to-end | Full user workflows in a browser | Playwright | Phase G/H |
| Performance | PERF NFRs on 100k–150k rows | pytest-benchmark; Locust (concurrency) | Phase H |
| Security | OWASP Top 10:2025 checks, authorisation, upload hardening, dependency and supply-chain audit (A03:2025) | OWASP ZAP baseline, pip-audit, npm audit, custom tests | Phase H |
| Usability | SUS, task success | Moderated sessions (**only after Egerton University's ethics procedure is confirmed and informed consent is obtained**; see [SECURITY_PRIVACY_AND_ETHICS.md](../09_security/SECURITY_PRIVACY_AND_ETHICS.md) §12) | Phase H |
| Accessibility | WCAG 2.1 AA | axe-core (Playwright), manual keyboard pass | Phase H |
| Regression | Re-run the full automated suite on every PR | GitHub Actions CI | Continuous |
| Acceptance | "Must" requirements against acceptance criteria with the supervisor | Checklist + demo script | Phase H end |

## 2. Test data
- **Primary fixtures:** the synthetic raw, reference and injection-log files (ground truth enables exact assertions).
- **Small fixtures:** hand-built 10–50 row CSVs per edge case (empty file, header only, duplicate columns, BOM, semicolon delimiter, all-null column, zero teachers).
- **Scaled files:** generated with `generate_dataset.py --n-records 150000` for performance tests.

## 3. Environments
Local (developer) → CI (GitHub Actions; PostgreSQL service container) → staging or demo deployment. Reference server for PERF tests: 2 vCPU, 4 GB RAM (document the actual hardware used).

## 4. Entry and exit criteria
- **Entry (per level):** the feature is implemented, unit tests are written, and the build is green.
- **Exit (release):** 100% of "Must" acceptance tests pass; ≥ 80% line coverage of the analytics core; 0 open Critical/High defects; PERF NFRs met; ZAP and dependency scans show 0 High/Critical; SUS ≥ 68.

## 5. Defect management
GitHub Issues with labels `bug`, `severity:critical|high|medium|low`, and `module:*`. Each defect links the failing test ID. Critical: data loss, security breach, or wrong model output. High: a feature unusable. Medium: workaround available. Low: cosmetic.

## 6. Sample test cases

Columns: **ID · Name · Objective · Preconditions · Input · Expected result · Actual result · Status**. *Actual* and *Status* are placeholders, to be completed during execution.

### 6.1 Dataset management
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-DM-01 | Upload valid CSV | Verify FR-DM-01 | Logged in as Analyst | Synthetic raw CSV (101,000 × 61) | 201; version 1 created; inspection shows 101,000 rows, 61 columns; SHA-256 stored | _ | _ |
| TC-DM-02 | Reject invalid files | Verify FR-DM-02 | Analyst | (a) a .xlsx renamed to .csv; (b) a 60 MB CSV; (c) a CSV with duplicate headers | (a) 422 `CSV_PARSE_ERROR` or type error; (b) 413; (c) 422 `DUPLICATE_COLUMNS`; no dataset created | _ | _ |
| TC-DM-03 | Inspection accuracy | Verify FR-DM-03 | Dataset uploaded | Open inspection | Null counts per column equal pandas `isna().sum()` on the same file | _ | _ |
| TC-DM-04 | Metadata completeness | Verify FR-DM-04 | Dataset uploaded | GET dataset | All metadata fields present and non-null | _ | _ |
| TC-DM-05 | Original immutability | Verify FR-DM-07, NFR-INT-01 | v1 exists | Commit a cleaning operation | v2 created; v1 SHA-256 unchanged; lineage v1 → v2 | _ | _ |
| TC-DM-06 | Column mapping | Verify FR-DM-09 | Analyst | CSV whose headers differ from the schema (e.g., `County Name`, `Total Enrolment`) | Mapping step suggests the canonical columns; after confirmation the version uses canonical names; unmapped columns are listed | _ | _ |

### 6.2 Validation
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-DV-01 | Schema validation | FR-DV-01 | Raw CSV with one column removed | Validate | Error "missing column X" | _ | _ |
| TC-DV-02 | Missing-value counts | FR-DV-02 | Raw v1 | Validate | Counts equal the reference figures (e.g., `students_with_special_needs` 5,059) | _ | _ |
| TC-DV-03 | Duplicate detection | FR-DV-03 | Raw v1 | Validate | 800 exact duplicates; 200 conflicting key duplicates identified as conflicting | _ | _ |
| TC-DV-04 | Type inconsistencies | FR-DV-04 | Raw v1 | Validate | Every log entry with issue_type in {text_in_numeric, thousands_separator, currency_prefix, percent_suffix} appears in the issue sample sets or counts (100% recall vs the log) | _ | _ |
| TC-DV-05 | Invalid and impossible values | FR-DV-05 | Raw v1 | Validate | All `negative_value`, `impossible_zero`, `sentinel_value`, `out_of_range`, `division_by_zero` cells flagged | _ | _ |
| TC-DV-06 | Identifier and year formats | FR-DV-07 | Raw v1 | Validate | 504 malformed + 202 missing school IDs; 605 non-standard years | _ | _ |
| TC-DV-07 | Categorical suggestions | FR-DV-06 | Raw v1 | Category suggestions for `county` | All non-canonical values listed; ≥ 95% mapped to the correct canonical value (checked against the reference) | _ | _ |
| TC-DV-08 | Outlier flagging | FR-DV-08 | Raw v1 | Validate with IQR 1.5, grouped by level | All 120 `outlier_extra_zero` rows flagged; data unchanged (hash equal) | _ | _ |
| TC-DV-09 | Cross-column rules | FR-DV-09 | Raw v1 | Validate | Rule counts equal `validation_report.md` (e.g., sub-county mismatch 291) | _ | _ |
| TC-DV-10 | No false positives on clean data | FR-DV-01…11 | Reference CSV uploaded | Validate | 0 Error-severity issues (structural nulls reported as Info) | _ | _ |
| TC-DV-11 | Validation report export | FR-DV-12 | Completed run | Export PDF and CSV | Files open; contain every check with severity and counts | _ | _ |

### 6.3 Cleaning
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-DC-01 | Median imputation scope | FR-DC-01 | v1 | Impute `teacher_experience_average` with the median by level | Only NaNs in that column change; the log records 4,043 rows; target rows untouched | _ | _ |
| TC-DC-02 | De-duplication | FR-DC-02 | v1 (synthetic raw) | Remove exact duplicates; resolve key conflicts with the rule "consistent with component totals" (`total_teachers = trained_teachers + untrained_teachers`), falling back to "keep most complete" | 0 exact duplicates, 0 duplicate keys; 1,000 rows removed and logged; `total_teachers` equals the reference value in ≥ 194 of the 200 conflicting records ("keep first" would give only 98) | _ | _ |
| TC-DC-03 | Numeric parsing | FR-DC-03 | v1 | Parse `annual_school_budget` | "1,234,500" → 1234500; "KES 1234500" → 1234500; "N/A" → NaN; ≥ 99% of formatted cells equal the reference | _ | _ |
| TC-DC-04 | Category standardisation | FR-DC-04 | v1 | Apply the county and ownership mappings | 100% of injected variant cells equal the reference values | _ | _ |
| TC-DC-05 | Identifier normalisation | FR-DC-05 | v1 | Normalise school_id and year | "sch-000074" → "SCH-000074"; "FY2019" → 2019; ≥ 99% match the reference | _ | _ |
| TC-DC-06 | Outlier action logged | FR-DC-06 | Outliers flagged | Set 10× enrollment rows to NaN with a reason | Rows not deleted; log contains the reason; row count unchanged | _ | _ |
| TC-DC-07 | Preview = apply; revert | FR-DC-08, FR-DC-11 | v1 | Preview then commit; then revert to v1 | Preview count = applied count; head = v1 after revert; v2 still exists | _ | _ |
| TC-DC-08 | Before/after comparison | FR-DC-10 | v1, v2 | Compare | Row and null deltas equal independent pandas computations | _ | _ |

### 6.4 EDA
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-EDA-01 | Descriptive statistics | FR-EDA-01 | Reference uploaded | Summary of `mean_exam_score` | mean 51.40, SD 11.70, median 51.32 (matching pandas to 1e-9) | _ | _ |
| TC-EDA-02 | Frequencies | FR-EDA-02 | Reference | `performance_category` | Average 45,710; Good 31,899; Below average 16,552; Excellent 5,839 | _ | _ |
| TC-EDA-03 | Correlation | FR-EDA-04 | Reference | Pearson for 5 features | Equals `DataFrame.corr()` | _ | _ |
| TC-EDA-04 | Group comparison | FR-EDA-06 | Reference | Median PTR by ownership | Public 37.1, Private 18.4 | _ | _ |
| TC-EDA-05 | Disparity metrics | FR-EDA-08 | 5-row fixture | P90/P10, CV | Equal hand-calculated values | _ | _ |
| TC-EDA-06 | Chart export | FR-EDA-10 | EDA chart displayed | Export as PNG and SVG; add to a report | Both files are valid images of the displayed chart; the report lists the chart with its caption and data version | _ | _ |

### 6.5 Feature engineering
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-FE-01 | PTR formula | FR-FE-01 | Reference | Compute PTR | \|computed − reference\| ≤ 0.01 for all rows | _ | _ |
| TC-FE-02 | TPR formula | FR-FE-02 | Reference | Compute TPR | Matches to 1e-4 | _ | _ |
| TC-FE-03 | PPC and funding per pupil | FR-FE-03/04 | Reference | Compute | Match to 0.01 | _ | _ |
| TC-FE-04 | Infrastructure score | FR-FE-05 | Reference | Compute with default weights | Match to 0.01; result in [0, 100] | _ | _ |
| TC-FE-05 | Zero denominator | FR-FE-10 | Fixture with total_teachers = 0 | Compute PTR | NaN + warning count 1; no inf | _ | _ |
| TC-FE-06 | Leakage guard | FR-FE-09 | Feature set UI/API | Select `performance_category` | Blocked; 422 `TARGET_LEAKAGE` | _ | _ |

### 6.6 Model training and evaluation
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-MT-01 | Train Linear Regression | FR-MT-01 | Cleaned feature set | Default configuration | Job succeeds; R² > baseline; metrics stored | _ | _ |
| TC-MT-02 | Train Logistic Regression | FR-MT-02 | Cleaned feature set | Balanced, threshold policy recall ≥ 0.8 | ROC-AUC > 0.5 (CI excludes 0.5); stored threshold in (0, 1) | _ | _ |
| TC-MT-03 | Random split acknowledgement | FR-MT-03/04 | — | Random split without acknowledgement | 422; with acknowledgement the model is labelled "random split" | _ | _ |
| TC-MT-04 | Group disjointness | FR-MT-04 | Trained model | Inspect the stored split | Intersection of train and test school IDs = ∅ | _ | _ |
| TC-MT-05 | Group CV | FR-MT-05 | — | 5 folds | 5 fold results; mean ± SD reported | _ | _ |
| TC-MT-06 | Metric correctness | FR-MT-07 | Fixture predictions | Compute metrics | Equal sklearn functions | _ | _ |
| TC-MT-07 | Missing target excluded | FR-DC-01, BR-08 | Cleaned version of the synthetic raw file (de-duplicated; 1,500 missing and 100 out-of-range scores, which are set to null by the cleaning rules → 1,600 null targets) | Train | Training and evaluation rows exclude the 1,600 rows; the count is reported | _ | _ |
| TC-MT-08 | Reproducibility | NFR-REP-01 | Stored config | Retrain on the same version and seed | Metrics identical (≤ 1e-9) | _ | _ |
| TC-MT-09 | Background training job | FR-MT-12 | Analyst | Start training; poll the job | Status moves queued → running → succeeded (or failed with a message); the UI stays responsive; the result links to the model | _ | _ |

### 6.7 Prediction, classification, comparison, reports, dashboard
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-PR-01 | Batch prediction | FR-PR-01/07 | Active LR model | Version v_clean | Run stored; one result per row | _ | _ |
| TC-PR-02 | Predicted vs actual | FR-PR-03 | Run | View | Residual = actual − predicted | _ | _ |
| TC-PR-03 | Missing features | FR-PR-06 | Version lacking a feature | Predict | 422 listing the missing columns | _ | _ |
| TC-PR-04 | Extrapolation warning | FR-PR-06 | What-if | PTR = 250 | Warning shown; prediction labelled extrapolated | _ | _ |
| TC-PR-05 | Single-school what-if | FR-PR-02 | Active LR and LogR models | Enter one school's indicators in the form | Predicted score and risk probability equal the model applied to the same row (tolerance 1e-9); inputs validated against the schema ranges | _ | _ |
| TC-CL-01 | Probabilities | FR-CL-01 | Active LogR | Classify | All probabilities in [0, 1] | _ | _ |
| TC-CL-02 | Threshold what-if | FR-CL-02 | Run | Threshold 0.3 → 0.7 | Recall decreases monotonically; confusion matrix sums to n | _ | _ |
| TC-CL-03 | Evaluation display | FR-CL-03 | Model | Open evaluation | ROC, PR, confusion matrix and metrics present | _ | _ |
| TC-CL-04 | Contributions | FR-CL-04 | Run | School row | Σ contributions + intercept = logit (tolerance 1e-6) | _ | _ |
| TC-CL-05 | Subgroup metrics | FR-CL-06 | Model | Group by urban_rural | Per-group recall and FPR shown | _ | _ |
| TC-CP-01 | Compare schools | FR-CP-01 | Version | 3 school IDs, 2024 | Values equal the dataset rows | _ | _ |
| TC-CP-02 | Peer median | FR-CP-04 | Version | Toggle peers | Median equals the pandas group median | _ | _ |
| TC-CP-03 | Selection limits | FR-CP-01 | — | 1 school; 11 schools | 422 in both cases | _ | _ |
| TC-RP-01 | Data quality PDF | FR-RP-01/05/08 | Validation run | Generate | PDF contains versions, timestamp, synthetic declaration, limitations | _ | _ |
| TC-RP-02 | Model evaluation PDF | FR-RP-02 | Model | Generate | Includes configuration, metrics, plots, coefficients | _ | _ |
| TC-RP-03 | CSV export | FR-RP-06 | Run | Export | Opens in Excel; numeric columns intact | _ | _ |
| TC-RP-04 | Report history | FR-RP-09 | 2 reports | List | Both listed and re-downloadable | _ | _ |
| TC-DB-01 | KPI correctness | FR-DB-01/02 | Reference | Dashboard | Records 100,000; schools 11,081; mean score 51.4 | _ | _ |
| TC-DB-02 | Filters | FR-DB-08 | Reference | Year = 2024 | Records 11,080 | _ | _ |

### 6.8 Users, security, performance, usability, accessibility, end-to-end
| ID | Name | Objective | Preconditions | Input | Expected result | Actual | Status |
|---|---|---|---|---|---|---|---|
| TC-UA-01 | Login | FR-UA-01 | User exists | Valid / invalid credentials | 200 / 401; 6th attempt within 1 minute gives 429 | _ | _ |
| TC-UA-02 | Role enforcement | FR-UA-02 | Viewer token | POST /models | 403 | _ | _ |
| TC-UA-03 | Object-level access | FR-UA-02 | Analyst B | GET Analyst A's unshared dataset | 404/403 (no information leak) | _ | _ |
| TC-UA-04 | User management | FR-UA-03 | Administrator | Deactivate the last Administrator account | 409 | _ | _ |
| TC-UA-05 | Audit entries | FR-UA-04 | — | Upload, commit, train | 3 audit rows with user, action, entity | _ | _ |
| TC-SEC-01 | Password storage | NFR-SEC-01 | — | Inspect the DB | Argon2id or bcrypt hashes only | _ | _ |
| TC-SEC-02 | Token expiry | NFR-SEC-01 | — | Expired token | 401 | _ | _ |
| TC-SEC-03 | Malicious upload | NFR-SEC-02 | — | ZIP renamed .csv; 1 GB file | Rejected; no file persisted | _ | _ |
| TC-SEC-04 | SQL injection | OWASP A05:2025 (Injection) | — | `q=' OR 1=1--` on search | Treated as a literal; no error leak | _ | _ |
| TC-SEC-05 | XSS in cell values | OWASP A05:2025 (Injection) | CSV with `<script>` in school_name | View preview | Rendered as text | _ | _ |
| TC-SEC-06 | CSV injection | NFR-SEC-02 | Value `=HYPERLINK(...)` | Export CSV | Cell prefixed with `'` | _ | _ |
| TC-SEC-07 | PII column rejection | NFR-PRIV-01 | CSV with `pupil_name`, `date_of_birth` | Upload | 422 `PII_COLUMN_DETECTED` | _ | _ |
| TC-SEC-08 | Scans | NFR-SEC-03 | Release build | ZAP baseline, pip-audit, npm audit | 0 High/Critical | _ | _ |
| TC-PERF-01 | Upload performance | NFR-PERF-01 | Reference server | 100k CSV | ≤ 15 s | _ | _ |
| TC-PERF-02 | Validation performance | NFR-PERF-02 | — | 100k rows | ≤ 30 s | _ | _ |
| TC-PERF-03 | UI responsiveness | NFR-PERF-03 | 10 concurrent users (Locust) | Dashboard and EDA requests | p95 ≤ 2 s | _ | _ |
| TC-PERF-04 | Training time | NFR-PERF-04 | — | LR and LogR, 5-fold, 100k | ≤ 60 s each | _ | _ |
| TC-PERF-05 | Prediction time | NFR-PERF-05 | — | 100k rows | ≤ 10 s | _ | _ |
| TC-USE-01 | SUS | NFR-USE-01 | 5–8 consenting participants; ethics procedure confirmed | Standard SUS after the tasks | Mean ≥ 68 | _ | _ |
| TC-USE-02 | Task completion | NFR-USE-01 | Same | 6 core tasks | ≥ 90% unaided completion | _ | _ |
| TC-ACC-01 | Accessibility scan | NFR-ACC-01 | All pages | axe-core + keyboard pass | 0 serious or critical issues; every chart has a table view | _ | _ |
| TC-E2E-01 | Full pipeline | All Must | Fresh system | Upload raw → validate → clean (recipe) → EDA → features → train LR and LogR → predict → classify → compare → report | Completes without error; report downloadable | _ | _ |
| TC-E2E-02 | Viewer journey | Roles | Shared dataset | Viewer opens dashboard, compare, report | Read-only access works; write actions hidden or 403 | _ | _ |
| TC-E2E-03 | Iteration | Workflow | Trained model on v2 | Clean to v3 | Model marked "based on an earlier version"; retrain possible | _ | _ |

## 7. ML-specific quality checks (automated)
- **Leakage tests:** assert that the feature lists exclude target-derived and identifier columns; group disjointness; temporal ordering.
- **Sanity bounds** on the synthetic reference data: LR R² within [0.5, 0.8]; LogR ROC-AUC within [0.8, 0.95]. Values outside these ranges indicate a pipeline bug (too low) or leakage (too high).
- **Invariance tests:** shuffling row order does not change metrics (fixed seed, group split by ID).
- **Directional tests:** increasing PTR (other features fixed) does not increase the predicted score in the fitted synthetic model (expected negative association).

## 8. Regression testing
All automated tests run in CI on every push and PR. Merges require a green build. Performance tests run nightly or before releases.
