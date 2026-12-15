# Software Requirements Specification (SRS)

**System:** School-Level Performance and Resource Allocation Analytics System (SPRAAS)
**Version:** 1.1 (approved baseline; 1.0 was the pre-development baseline) · **Structure:** adapted from ISO/IEC/IEEE 29148:2018 (successor to IEEE 830)
**Priority scheme:** MoSCoW: **M**ust / **S**hould / **C**ould / **W**on't (this release)
**Status:** **approved baseline, v1.1.** The project supervisor approved the requirements together with the project scope, objectives, synthetic-dataset approach and underperformance definition. The approval was recorded on 2026-12-03 on the author's instruction.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-03 | Pre-development baseline |
| 1.1 | 2026-12-03 | Supervisor approval recorded. FR-DC-02 refined: the conflict-resolution rule "keep the record consistent with its component totals" was added, because the dataset verification showed that "keep first" retains the inserted conflicting copy in 102 of 200 cases. References updated to OWASP Top 10:2025. No requirement was added or removed; the counts are unchanged |

Any further change to an approved requirement must be recorded in this table and reflected in the RTM in the same commit.

---

## 1. Introduction

### 1.1 Purpose
This SRS specifies the functional and non-functional requirements of SPRAAS. It is the baseline for design, implementation, testing and acceptance.

### 1.2 Scope
SPRAAS is a web-based decision-support system for school-level (aggregate) educational data. It supports dataset management, validation, cleaning, EDA, feature engineering, Linear and Logistic Regression modelling, prediction, risk classification, school comparison, dashboards and reporting. It does **not** allocate resources automatically and does **not** process learner-level personal data.

### 1.3 Definitions
| Term | Definition |
|---|---|
| School-year record | One row describing one school in one academic year |
| Dataset version | An immutable snapshot of a dataset (the original upload or the result of committed cleaning operations) |
| Cleaning operation | A parameterised, logged transformation applied to a dataset version, producing a new version |
| Underperformance | `mean_exam_score` below the 25th percentile of its academic-year × education-level cohort. **Supervisor-approved definition.** The system keeps it configurable so that an alternative (for example, an absolute threshold) can be analysed, but the approved definition is the default and is the one used for reported results |
| Group split | A train/test partition where all records of a school fall on the same side |
| Leakage | Use of information during training that would not be available at prediction time, or that is derived from the target |

See also [PROJECT_GLOSSARY.md](../../docs/PROJECT_GLOSSARY.md).

### 1.4 References
Project Initiation Document; Data Science Methodology; Dataset Schema (`dataset/schema/dataset_schema.json`); ISO/IEC/IEEE 29148:2018; WCAG 2.1 (W3C, 2018); OWASP Top 10:2025 (OWASP Foundation, 2025). Full entries: [REFERENCES.md](../../docs/REFERENCES.md).

## 2. Overall description

### 2.1 Product perspective
A new, self-contained system with three tiers: a browser client (Next.js), an API (FastAPI) with analytics services (pandas, scikit-learn), and storage (PostgreSQL for metadata, plus file storage for dataset versions, model artefacts and reports).

### 2.2 User classes
| Role | Description | Permissions (summary) |
|---|---|---|
| **Analyst** | Planning officer, data analyst or researcher | All data and analysis functions on datasets they own or that are shared with them |
| **Viewer** | Decision-maker or school/county stakeholder | Read-only: dashboards, comparisons, predictions and reports for shared datasets |
| **Administrator** | System operator | User and role management, system settings, audit log; no special analytical rights |

### 2.3 Operating environment
Modern evergreen browsers (latest two versions of Chrome, Edge, Firefox and Safari); a server running Python ≥ 3.12 and PostgreSQL ≥ 15; desktop and laptop screens ≥ 1280 px (tablets supported for viewing).

### 2.4 Design and implementation constraints
- The tech stack is as specified in the architecture document.
- Only Linear and Logistic Regression are deployable models in this release. Other models may appear only as evaluation baselines.
- No learner-level personally identifiable information (PII) is accepted.
- Synthetic datasets must remain labelled as synthetic.

### 2.5 Assumptions and dependencies
See PID §11. Key dependency: input CSVs follow (or can be mapped to) the documented schema.

---

## 3. Functional requirements

Requirement format: **ID · Statement · Priority**. Acceptance criteria are given where they are not obvious. Test-case IDs are in the [RTM](REQUIREMENTS_TRACEABILITY_MATRIX.md).

### 3.A Dataset management (DM)
| ID | Requirement | P |
|---|---|---|
| FR-DM-01 | The system shall allow an Analyst to upload a CSV file (UTF-8 or UTF-8 with BOM; comma or semicolon delimiter auto-detected) of up to 50 MB. | M |
| FR-DM-02 | The system shall reject files that are not parseable CSV, exceed the size limit, contain no header row or have duplicate column names, with a specific error message. | M |
| FR-DM-03 | The system shall display dataset inspection information: row and column counts, column names, inferred types, null counts, and a paginated preview (default 50 rows). | M |
| FR-DM-04 | The system shall store dataset metadata: name, description, source note, synthetic flag, uploader, upload timestamp, file size, SHA-256 hash, row and column counts. | M |
| FR-DM-05 | The system shall list datasets with search, sort and soft-delete (owner or Administrator only). | M |
| FR-DM-06 | The system shall let the user select a dataset version as the active context for analysis. | M |
| FR-DM-07 | The system shall preserve the original upload as an immutable version, and create a new version for every committed set of cleaning operations, recording parent–child lineage. | M |
| FR-DM-08 | The system shall allow download of any dataset version as CSV. | S |
| FR-DM-09 | The system shall support mapping uploaded column names to the canonical schema columns. | S |
| FR-DM-10 | The system shall warn when an uploaded file's hash matches an existing dataset. | C |

### 3.B Data validation (DV)
| ID | Requirement | P |
|---|---|---|
| FR-DV-01 | The system shall validate the schema: required columns present, unexpected columns listed, and column order reported. | M |
| FR-DV-02 | The system shall report missing values per column (count, %) and per row (distribution of nulls per row). | M |
| FR-DV-03 | The system shall detect exact duplicate rows, and duplicate `(school_id, academic_year)` keys, distinguishing identical from conflicting duplicates. | M |
| FR-DV-04 | The system shall detect type inconsistencies: values in numeric columns that do not parse (e.g., "N/A", "1,050", "KES 1234", "54%"), with counts and examples. | M |
| FR-DV-05 | The system shall detect invalid and impossible numeric values: out of schema range, negative counts, zero teachers or classrooms, sentinel codes (-999, 9999), infinite values. | M |
| FR-DV-06 | The system shall detect categorical values outside the allowed set and propose a canonical mapping (trim/case-fold, known synonyms, closest match with a similarity score). | M |
| FR-DV-07 | The system shall detect missing and malformed school identifiers (pattern `SCH-NNNNNN`) and non-standard academic-year formats. | M |
| FR-DV-08 | The system shall flag suspicious statistical outliers using the IQR rule (1.5 × IQR, configurable) and robust z-score (MAD > 3.5), within optional groups (e.g., by education level). Flagging shall not modify data. | M |
| FR-DV-09 | The system shall evaluate cross-column rules: sums (male + female = total), component ≤ total, dependency rules (internet ⇒ electricity), flag/count consistency, and geography (sub-county ∈ county, region = region of county). | M |
| FR-DV-10 | The system shall recompute derived indicators from their components and report mismatches beyond tolerance. | S |
| FR-DV-11 | The system shall report panel inconsistencies: static attributes (level, ownership, county, name) that vary within a `school_id`. | S |
| FR-DV-12 | The system shall produce a validation report listing each check with severity (Error/Warning/Info), affected-row count, sample rows, and recommended action; exportable as CSV and PDF. | M |
| FR-DV-13 | The system shall compute a summary data-quality score per dimension (completeness, validity, consistency, uniqueness). | S |

### 3.C Data cleaning (DC)
| ID | Requirement | P |
|---|---|---|
| FR-DC-01 | The system shall provide missing-value strategies per column: leave, drop rows, impute (mean, median, mode, constant, group-wise median), and add a missing-indicator column. Rows with a missing **target** shall be excluded from supervised training rather than imputed by default. | M |
| FR-DC-02 | The system shall remove exact duplicates and resolve key conflicts by rule (keep the record consistent with its component totals, keep most complete, keep first, keep last) or by manual choice, and shall log the rule and the discarded values. | M |
| FR-DC-03 | The system shall correct types: strip thousands separators, currency prefixes and % suffixes; convert text tokens (N/A, unknown, -, ?) to null; cast to the schema type. | M |
| FR-DC-04 | The system shall standardise categorical and binary values (trim, case, synonym mapping table editable by the user, Yes/No normalisation). | M |
| FR-DC-05 | The system shall normalise identifiers (school ID pattern repair, year extraction from formats such as "2019/2020", "FY2019"). | M |
| FR-DC-06 | The system shall support outlier review: per flagged value, choose keep (with reason), set to null, cap (winsorise at chosen percentiles) or correct manually. No automatic deletion of outliers. | M |
| FR-DC-07 | The system shall resolve logical inconsistencies by recomputing derived columns from components, or by setting the conflicting value to null. | S |
| FR-DC-08 | The system shall preview each operation before it is applied (rows affected, before/after sample). | M |
| FR-DC-09 | The system shall log every applied operation: type, parameters, columns, rows affected, user, timestamp, input and output version. | M |
| FR-DC-10 | The system shall show before/after comparisons (row count, null counts, summary statistics, distribution plots) between any two versions. | M |
| FR-DC-11 | The system shall allow reverting to any previous version (versions are never overwritten). | S |
| FR-DC-12 | The system shall export the cleaning log as a reusable recipe (JSON) and apply a recipe to another dataset. | C |

### 3.D Exploratory data analysis (EDA)
| ID | Requirement | P |
|---|---|---|
| FR-EDA-01 | Numeric descriptive statistics: count, mean, median, mode, standard deviation, variance, min, max, quartiles and configurable quantiles, skewness, % missing. | M |
| FR-EDA-02 | Frequency distributions (counts, %) for categorical variables. | M |
| FR-EDA-03 | Missing-value analysis: per-column bar chart and missingness pattern view. | M |
| FR-EDA-04 | Correlation analysis (Pearson and Spearman) with a heatmap and a sortable table of correlations with the target. | M |
| FR-EDA-05 | Charts: histogram, box plot, scatter plot (with optional trend line), bar chart; interactive (hover, zoom). | M |
| FR-EDA-06 | Group comparisons with filters by education level, ownership, school type, urban/rural, region, county, and year. | M |
| FR-EDA-07 | Geographic comparisons: county and region summary tables and ranked bar charts. | S |
| FR-EDA-08 | Disparity metrics for a chosen indicator: P90/P10 ratio, coefficient of variation, between-group gap, with group sizes. | S |
| FR-EDA-09 | Year trends for indicators (line charts by group). | S |
| FR-EDA-10 | Export charts (PNG/SVG) and add them to a report. | S |
| FR-EDA-11 | Choropleth map of county indicators. | C |

### 3.E Feature engineering (FE)
| ID | Requirement | P |
|---|---|---|
| FR-FE-01 | Compute pupil–teacher ratio = enrollment / teachers. | M |
| FR-FE-02 | Compute textbook-to-pupil ratio = (maths + English + science textbooks) / (3 × enrollment). | M |
| FR-FE-03 | Compute pupils per classroom = enrollment / classrooms. | M |
| FR-FE-04 | Compute funding per pupil = annual budget / enrollment. | M |
| FR-FE-05 | Compute infrastructure score (documented weights, shown to the user). | M |
| FR-FE-06 | Compute trained-teacher ratio and resource availability score. | S |
| FR-FE-07 | Provide additional transformations: log transform, female share, special-needs share, budget shares, new-school indicator, one-hot and ordinal encodings. | S |
| FR-FE-08 | Maintain a feature registry recording name, formula, inputs, availability timing and leakage flag. | M |
| FR-FE-09 | Prevent target leakage: block `mean_exam_score`, `performance_category` and `underperformance_status` (and features derived from them) from being selected as predictors of either target. | M |
| FR-FE-10 | Handle zero or invalid denominators by producing null plus a warning, never infinity. | M |

### 3.F Model training (MT)
| ID | Requirement | P |
|---|---|---|
| FR-MT-01 | Configure and train Linear Regression with target `mean_exam_score`. | M |
| FR-MT-02 | Configure and train Logistic Regression with target `underperformance_status`; options: regularisation strength C, class weighting (none or balanced). | M |
| FR-MT-03 | Feature selection UI listing eligible features, with leakage and collinearity warnings (e.g., the composite and its components selected together; VIF > 10). | M |
| FR-MT-04 | Split strategies: group hold-out by `school_id` (default), temporal (train ≤ year Y, test > Y), and random row split (allowed only with an explicit leakage warning). Fixed, recorded random seed. | M |
| FR-MT-05 | k-fold cross-validation using GroupKFold (default k = 5), reporting mean ± SD of metrics. | M |
| FR-MT-06 | Preprocessing (imputation, scaling, encoding) fitted on training folds only, inside a pipeline. | M |
| FR-MT-07 | Compute evaluation metrics: MAE, RMSE, R² (regression); accuracy, precision, recall, F1, ROC-AUC, PR-AUC, confusion matrix (classification). | M |
| FR-MT-08 | Train baseline models automatically (mean predictor; prior/majority classifier) for comparison. | M |
| FR-MT-09 | Store model metadata: dataset version, features, target, hyper-parameters, split strategy, seed, metrics, coefficients, library versions, user, timestamp. | M |
| FR-MT-10 | Version models in a registry; allow one model per task to be marked *active*. | M |
| FR-MT-11 | Compare models side by side (metrics, features, coefficients). | S |
| FR-MT-12 | Run training as a background job with status (queued, running, succeeded, failed). | S |
| FR-MT-13 | Report inferential statistics for Linear Regression: coefficient standard errors, 95% CIs, p-values and VIF. | S |

### 3.G Performance prediction (PR)
| ID | Requirement | P |
|---|---|---|
| FR-PR-01 | Predict mean examination score for all rows of a selected dataset version (batch) using a chosen model. | M |
| FR-PR-02 | Predict for a single school entered through a form (what-if analysis). | S |
| FR-PR-03 | Display predicted and actual values, residuals, and a predicted-vs-actual plot. | M |
| FR-PR-04 | Display the model's evaluation metrics and a limitations notice with every prediction view. | M |
| FR-PR-05 | Show approximate prediction intervals derived from cross-validated residuals. | C |
| FR-PR-06 | Validate prediction inputs against the model's feature schema, and warn when inputs fall outside the training range (extrapolation). | M |
| FR-PR-07 | Store prediction runs (model version, dataset version, timestamp, results). | M |

### 3.H Underperformance classification (CL)
| ID | Requirement | P |
|---|---|---|
| FR-CL-01 | Classify schools with the Logistic Regression model, outputting probability and predicted class. | M |
| FR-CL-02 | Display the decision threshold (default 0.5 or the stored policy threshold), and allow interactive adjustment with live precision, recall and confusion-matrix updates. Saving a new threshold creates a new model configuration. | M |
| FR-CL-03 | Display evaluation results: confusion matrix, ROC and PR curves, accuracy, precision, recall, F1, ROC-AUC, PR-AUC. | M |
| FR-CL-04 | Show, per school, the top contributing features (coefficient × standardised value). | S |
| FR-CL-05 | Use "flagged for review" language, and allow reviewers to record a note or decision per flagged school. | S |
| FR-CL-06 | Report classification metrics by subgroup (urban/rural, ownership, region, level). | S |

### 3.I School comparison (CP)
| ID | Requirement | P |
|---|---|---|
| FR-CP-01 | Select 2–10 schools (search by ID or name) and compare their indicators in a table. | M |
| FR-CP-02 | Compare resources and infrastructure visually (grouped bars or radar on normalised scales). | M |
| FR-CP-03 | Compare predicted and actual performance, and underperformance probability. | M |
| FR-CP-04 | Compare a school with its peer-group median (same level, ownership and location type). | S |
| FR-CP-05 | Compare geographic groups (county or region). | S |
| FR-CP-06 | Show a school's indicator trends across years. | S |

### 3.J Reporting (RP)
| ID | Requirement | P |
|---|---|---|
| FR-RP-01 | Generate a dataset quality report (validation results and cleaning log). | M |
| FR-RP-02 | Generate a model evaluation report (configuration, metrics, plots, coefficients, limitations). | M |
| FR-RP-03 | Generate a school comparison report. | S |
| FR-RP-04 | Generate an analysis summary (key EDA tables and charts, disparity metrics). | S |
| FR-RP-05 | Export reports to PDF. | M |
| FR-RP-06 | Export tables to CSV. | M |
| FR-RP-07 | Export charts to PNG or SVG. | S |
| FR-RP-08 | Include in every report: dataset version, model version, generation timestamp, author, the synthetic-data declaration (where applicable) and a limitations statement. | M |
| FR-RP-09 | Keep a report history with re-download. | S |

### 3.K Dashboard (DB)
| ID | Requirement | P |
|---|---|---|
| FR-DB-01 | Show overall dataset statistics: records, schools, years, counties. | M |
| FR-DB-02 | Show average (and median) examination performance, overall and by level. | M |
| FR-DB-03 | Show resource-availability summaries (median PTR, textbook ratio, infrastructure score). | M |
| FR-DB-04 | Show resource-disparity highlights (largest gaps across groups). | S |
| FR-DB-05 | Show underperformance classifications (counts and rates by group) from the active model. | M |
| FR-DB-06 | Show active model performance metrics. | M |
| FR-DB-07 | Show a dataset-quality summary for the active version. | M |
| FR-DB-08 | Provide global filters (year, level, region, ownership). | S |

### 3.L Users and administration (UA)
| ID | Requirement | P |
|---|---|---|
| FR-UA-01 | Authenticate users with email and password. | M |
| FR-UA-02 | Enforce role-based authorisation (Analyst, Viewer, Administrator) on every API endpoint. | M |
| FR-UA-03 | Allow Administrators to create, deactivate and change the roles of users. | M |
| FR-UA-04 | Record an audit log of security- and data-relevant events (login, upload, cleaning commit, training, deletion, role change); viewable by Administrators. | S |
| FR-UA-05 | Allow dataset owners to share a dataset with specific users (read-only). | S |
| FR-UA-06 | Self-service password reset by email. | C |
| — | Automatic resource allocation, learner-level data, and real-time integration with government systems. | W |

---

## 4. Non-functional requirements

| ID | Category | Requirement and measurable acceptance criterion |
|---|---|---|
| NFR-PERF-01 | Performance | Upload, parse and inspect a 100,000 × 61 CSV (≈ 40 MB) in ≤ 15 s on the reference server (2 vCPU, 4 GB RAM). |
| NFR-PERF-02 | Performance | Full validation of 100k rows in ≤ 30 s. |
| NFR-PERF-03 | Performance | Common UI interactions (filter, chart render on aggregated data) respond in ≤ 2 s (95th percentile). |
| NFR-PERF-04 | Performance | Training Linear or Logistic Regression with 5-fold group CV on 100k rows in ≤ 60 s. |
| NFR-PERF-05 | Performance | Batch prediction for 100k rows in ≤ 10 s. |
| NFR-SCAL-01 | Scalability | Support datasets up to 150,000 rows and 100 columns without design change. Support 10 concurrent users on the reference server without breaching PERF-03. |
| NFR-USE-01 | Usability | SUS score ≥ 68 (n ≥ 5). ≥ 90% task completion for core tasks (upload, validate, clean, train, report) without assistance after a 10-minute demo. |
| NFR-USE-02 | Usability | Every error message states what went wrong and how to fix it. Destructive actions require confirmation. |
| NFR-REL-01 | Reliability | No data loss: committed versions persist across restarts. A failed operation leaves the prior version unchanged (atomic commits). |
| NFR-REL-02 | Reliability | Background job failures are reported with a reason. 0 silent failures in the test suite. |
| NFR-SEC-01 | Security | Passwords hashed with Argon2id or bcrypt; JWT or session tokens expire in ≤ 60 min (refresh allowed); HTTPS in deployment. |
| NFR-SEC-02 | Security | Upload hardening: extension and MIME check, size limit, CSV parsing in a sandboxed process with no formula execution, CSV-injection-safe exports (prefix cells starting with `= + - @`). |
| NFR-SEC-03 | Security | 0 High or Critical findings in an OWASP ZAP baseline scan and in the dependency audit (`pip-audit`, `npm audit`) at release. |
| NFR-PRIV-01 | Privacy | The system rejects or warns on columns resembling learner PII (e.g., names with birth dates, national IDs) by name-pattern detection. It stores only school-level aggregates. |
| NFR-PRIV-02 | Privacy | Data retention: soft-deleted datasets are purged after a configurable period (default 30 days). |
| NFR-MAIN-01 | Maintainability | Modular layered back end; ≥ 80% unit-test line coverage for analytics services; linting (ruff, ESLint) and formatting (black, Prettier) enforced in CI. |
| NFR-ACC-01 | Accessibility | WCAG 2.1 AA: keyboard-operable, contrast ≥ 4.5:1, every chart has a data-table alternative, form fields have labels. Measured by axe with 0 serious or critical issues. |
| NFR-INT-01 | Data integrity | Dataset versions are immutable and verified by SHA-256. Cleaning never modifies the original version. Recomputed derived values match formulas to within 0.01. |
| NFR-COMP-01 | Compatibility | Works on the latest two versions of Chrome, Edge, Firefox and Safari; exports open in Excel/LibreOffice and standard PDF readers. |
| NFR-AVL-01 | Availability | Demonstration deployment available ≥ 95% during the evaluation period (best effort on free tiers). |
| NFR-EXP-01 | Explainability | Every model view shows its features, coefficients (with direction), metrics and a plain-language limitations statement. Every classification shows its probability and threshold. |
| NFR-AUD-01 | Auditability | 100% of cleaning, training, prediction and report actions are traceable to the user, timestamp, input version and parameters. |
| NFR-REP-01 | Reproducibility | Re-running a stored model configuration on the same dataset version with the same seed reproduces the metrics exactly (to within 1e-9) on the same library versions. |

---

## 5. External interface requirements

- **User interface:** responsive web UI; see [UI_UX_REQUIREMENTS_AND_DESIGN.md](../08_ui_ux/UI_UX_REQUIREMENTS_AND_DESIGN.md).
- **Software interface:** REST/JSON API versioned under `/api/v1`; see [API_SPECIFICATION.md](../06_system_design/API_SPECIFICATION.md).
- **Data interface:** CSV input that follows `dataset_schema.json`; CSV, PDF and PNG/SVG outputs.

## 6. Data requirements

- The canonical schema is defined in `dataset/schema/dataset_schema.json` (61 columns) and explained in `DATA_DICTIONARY.md`.
- Record granularity: school-year. Primary key: (`school_id`, `academic_year`).

## 7. Requirement counts

| Module | Must | Should | Could |
|---|---|---|---|
| DM | 7 | 2 | 1 |
| DV | 10 | 3 | 0 |
| DC | 9 | 2 | 1 |
| EDA | 6 | 4 | 1 |
| FE | 8 | 2 | 0 |
| MT | 10 | 3 | 0 |
| PR | 5 | 1 | 1 |
| CL | 3 | 3 | 0 |
| CP | 3 | 3 | 0 |
| RP | 5 | 4 | 0 |
| DB | 6 | 2 | 0 |
| UA | 3 | 2 | 1 |
| **Total** | **75** | **31** | **5** |
