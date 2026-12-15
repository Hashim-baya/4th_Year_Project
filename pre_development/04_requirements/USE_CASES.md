# Use Case Specifications

Actors: **Analyst** (primary), **Viewer**, **Administrator**, **System** (background jobs). The use case diagram is in [UML_DIAGRAMS.md](../06_system_design/UML_DIAGRAMS.md#1-use-case-diagram).

Common precondition for all use cases: the actor is authenticated and authorised for the role named.

---

### UC-01 Upload a dataset
| Field | Content |
|---|---|
| Actor | Analyst |
| Description | Upload a school-level CSV file and register it as a new dataset (version 1, immutable). |
| Preconditions | The Analyst has a CSV file ≤ 50 MB. |
| Main flow | 1. The Analyst opens *Datasets → Upload*. 2. Selects the file and enters a name, description, source note and synthetic flag. 3. The system checks the extension, MIME type and size. 4. The system parses the CSV (detecting encoding and delimiter) and computes its SHA-256 hash. 5. The system stores the file as version 1 and records metadata. 6. The system shows the inspection view (dimensions, columns, inferred types, preview). 7. The system offers "Run validation". |
| Alternative flows | A1 (step 4): headers do not match the schema; the system offers column mapping (FR-DM-09). A2 (step 4): the hash matches an existing dataset; the system warns and asks to continue or cancel. |
| Exceptions | E1: wrong type or size, so the file is rejected with a reason (no record created). E2: parse error (malformed quoting, no header, duplicate columns), so the file is rejected with line information. E3: a PII-like column is detected, so the upload is blocked until the column is removed (NFR-PRIV-01). E4: a storage failure, so the transaction is rolled back. |
| Postconditions | The dataset and version 1 exist; an audit entry `dataset.upload` is written. |

### UC-02 Validate a dataset
| Field | Content |
|---|---|
| Actor | Analyst (System executes) |
| Description | Run all data-quality checks on a dataset version. |
| Preconditions | A dataset version exists. |
| Main flow | 1. The Analyst selects a version and clicks *Validate*. 2. The system creates a validation run (status *running*). 3. It executes schema, missing, duplicate, type, range, categorical, identifier, outlier, cross-column, derived and panel checks. 4. It stores the results with severity, counts and sample row indices. 5. It computes quality-dimension scores. 6. It sets status *completed* and notifies the UI. |
| Alternative flows | A1: the Analyst configures thresholds (IQR multiplier, outlier grouping) before running. |
| Exceptions | E1: the check engine fails, so the run is marked *failed* with an error; partial results are discarded. E2: the version was deleted mid-run, so the run is aborted. |
| Postconditions | The validation run and issues are persisted and linked to the version. |

### UC-03 Review validation results
| Field | Content |
|---|---|
| Actor | Analyst; Viewer (read-only) |
| Description | Inspect the issues found and decide on cleaning actions. |
| Preconditions | A completed validation run exists. |
| Main flow | 1. The actor opens the validation results. 2. The system shows a summary (quality scores, counts by severity). 3. The actor filters by severity, column or check. 4. The actor opens an issue to see sample rows and the recommended action. 5. The Analyst clicks "Fix in cleaning", which pre-fills a cleaning operation. 6. Optionally, the actor exports the report. |
| Alternative flows | A1: no errors are found, so the system suggests proceeding to EDA. |
| Exceptions | E1: the report export fails, so the system shows an error and allows a retry. |
| Postconditions | None (read-only), or a draft cleaning operation is created. |

### UC-04 Clean a dataset
| Field | Content |
|---|---|
| Actor | Analyst |
| Description | Apply logged cleaning operations, producing a new dataset version. |
| Preconditions | A dataset version is selected; validation is recommended (not mandatory). |
| Main flow | 1. The Analyst opens *Cleaning* for version *v*. 2. Chooses an operation (e.g., standardise categories in `county`) and parameters (mapping table). 3. The system previews the affected rows and before/after values. 4. The Analyst adds the operation to the pending list. 5. Steps 2–4 are repeated as needed. 6. The Analyst commits. 7. The system applies the operations in order to a copy, writes version *v+1*, logs each operation, and re-runs quick validation. 8. The system shows the before/after comparison. |
| Alternative flows | A1: the Analyst removes or reorders pending operations before committing. A2: the Analyst reverts to an earlier version (a new head pointer; nothing is deleted). A3: the Analyst applies a saved recipe (FR-DC-12). |
| Exceptions | E1: an operation is invalid for the column type, so it is rejected at preview. E2: a failure during commit means no new version is created, *v* is unchanged, and the error is shown. E3: an operation would drop more than 20% of rows, so explicit confirmation is required. |
| Postconditions | Version *v+1* exists with lineage to *v*; cleaning-log entries are stored; the original version is untouched. |

### UC-05 Conduct exploratory data analysis
| Field | Content |
|---|---|
| Actor | Analyst; Viewer (on shared datasets) |
| Description | Explore distributions, relationships and group or geographic differences. |
| Preconditions | A dataset version is selected (preferably cleaned). |
| Main flow | 1. The actor opens *EDA*. 2. The system shows the summary statistics table. 3. The actor selects a variable and chart type (histogram, box, scatter, bar). 4. The actor applies group filters or a grouping variable. 5. The system renders interactive charts with a table alternative. 6. The actor opens the correlation heatmap and the disparity metrics. 7. Optionally, the actor adds a chart to a report. |
| Alternative flows | A1: geographic view (county or region tables and bars). A2: year-trend view. |
| Exceptions | E1: a non-numeric variable is chosen for a numeric chart, so the system offers a suitable chart. E2: too many categories (> 50), so the system shows the top N plus "Other". |
| Postconditions | Optional chart artefacts are saved. |

### UC-06 Engineer features
| Field | Content |
|---|---|
| Actor | Analyst |
| Description | Compute documented features and register them for modelling. |
| Preconditions | A cleaned dataset version with the required component columns. |
| Main flow | 1. The Analyst opens *Features*. 2. The system lists the available feature definitions (formula, inputs, timing, leakage flag) and checks that the inputs exist. 3. The Analyst selects features (e.g., PTR, TPR, infrastructure score, log funding per pupil). 4. The system previews distributions and null counts. 5. The Analyst confirms. 6. The system computes the features and stores a feature set linked to the version. |
| Alternative flows | A1: the Analyst views or adjusts infrastructure-score weights; a new feature definition version is created. |
| Exceptions | E1: a missing input column means that feature is unavailable, with the reason shown. E2: zero denominators produce null values and a warning count (FR-FE-10). |
| Postconditions | A feature set is persisted; the feature registry is updated. |

### UC-07 Train a Linear Regression model
| Field | Content |
|---|---|
| Actor | Analyst (System runs the job) |
| Description | Train and cross-validate a Linear Regression model predicting `mean_exam_score`. |
| Preconditions | A feature set exists; target non-null rows ≥ 1,000 (configurable). |
| Main flow | 1. The Analyst opens *Training → Linear Regression*. 2. Selects features (leakage-flagged ones are blocked) and preprocessing (imputation, scaling, encoding). 3. Selects a split strategy (default: group by `school_id`, 80/20) and CV folds (default 5). 4. Clicks *Train*. 5. The system queues a job, builds the pipeline, and fits on training folds. 6. Computes CV and hold-out metrics (MAE, RMSE, R²), baseline metrics, coefficients, CIs and VIF. 7. Stores the model artefact and metadata as a new model version. 8. Shows the results. |
| Alternative flows | A1: temporal split (train ≤ year Y). The system then permits `previous_year_mean_score` with an informational note. A2: random split, which the system allows only after a leakage warning is acknowledged; the result is labelled accordingly. |
| Exceptions | E1: training fails (singular matrix, no rows), so the job is *failed* with the reason. E2: VIF > 10, so a warning is shown and training is not blocked. |
| Postconditions | A model version with complete metadata exists; an audit entry is written. |

### UC-08 Train a Logistic Regression model
| Field | Content |
|---|---|
| Actor | Analyst |
| Description | Train and cross-validate a Logistic Regression model classifying `underperformance_status`. |
| Preconditions | As UC-07; the target label is present (or defined through the configured cohort rule *before* splitting). |
| Main flow | As UC-07 steps 1–8, with these options: regularisation C, class weight (none or balanced), decision-threshold policy (default 0.5, or a threshold chosen on validation folds to reach a target recall). Metrics: accuracy, precision, recall, F1, ROC-AUC, PR-AUC, confusion matrix; prior baseline. |
| Alternative flows | A1: the label is missing, so the system derives it from `mean_exam_score` using the documented cohort-quantile rule and records the definition. |
| Exceptions | E1: a single class in a training fold means CV fails, with a message to reduce folds. E2: convergence warning, so max_iter is increased or scaling suggested; the warning is recorded. |
| Postconditions | A model version is stored. |

### UC-09 Evaluate models
| Field | Content |
|---|---|
| Actor | Analyst; Viewer (read-only) |
| Description | Review the evaluation of one model, or compare several. |
| Preconditions | ≥ 1 trained model. |
| Main flow | 1. The actor opens *Evaluation*. 2. Selects one or more model versions. 3. The system displays metrics (CV mean ± SD and hold-out), baseline comparison, residual plots (regression) or ROC/PR curves and confusion matrix (classification), coefficients, and subgroup metrics. 4. The Analyst marks a model as *active* for its task. |
| Alternative flows | A1: compare models side by side (FR-MT-11). |
| Exceptions | E1: models were trained on different dataset versions, so the system shows a comparability warning. |
| Postconditions | Optionally, the active model is changed (audited). |

### UC-10 Predict performance
| Field | Content |
|---|---|
| Actor | Analyst; Viewer (view stored predictions) |
| Description | Generate predicted mean examination scores. |
| Preconditions | An active (or chosen) Linear Regression model; a dataset version with the required features. |
| Main flow | 1. The actor opens *Predictions → Performance*. 2. Selects the dataset version and model. 3. The system validates the features and warns about out-of-range values. 4. The system predicts and stores a prediction run. 5. Displays predicted vs actual, residuals, metrics and the limitations notice. 6. The actor filters, sorts and exports. |
| Alternative flows | A1: single-school what-if form (FR-PR-02). |
| Exceptions | E1: a required feature is missing, so the run is blocked and the missing columns listed. |
| Postconditions | The prediction run is stored. |

### UC-11 Classify underperforming schools
| Field | Content |
|---|---|
| Actor | Analyst; Viewer |
| Description | Produce risk probabilities and flags for review. |
| Preconditions | An active Logistic Regression model; a compatible dataset version. |
| Main flow | 1. The actor opens *Predictions → Risk*. 2. The system computes probabilities and classes at the model's threshold. 3. Displays a ranked list ("flagged for review"), probability bars, top contributing features per school and the threshold explanation. 4. The actor adjusts the threshold in a what-if slider; the confusion matrix and metrics update (labelled rows only). 5. The Analyst records a review note for selected schools. 6. The actor exports the list. |
| Alternative flows | A1: the Analyst saves the threshold as a new model configuration. |
| Exceptions | E1: as UC-10 E1. |
| Postconditions | The classification run and review notes are stored. |

### UC-12 Compare schools
| Field | Content |
|---|---|
| Actor | Analyst; Viewer |
| Description | Compare selected schools or groups across indicators and predictions. |
| Preconditions | A dataset version is selected; predictions are optional. |
| Main flow | 1. The actor opens *Compare*. 2. Searches for and selects 2–10 schools and a year. 3. The system shows a comparison table, normalised resource charts, predicted vs actual scores and risk probability. 4. The actor toggles peer-group median comparison. 5. Optionally, the actor views multi-year trends. 6. The actor adds the comparison to a report. |
| Alternative flows | A1: group comparison (county or region) instead of schools. |
| Exceptions | E1: a selected school has no record for the chosen year, so the system shows a gap and suggests the nearest year. |
| Postconditions | None, or a report section is saved. |

### UC-13 Generate reports
| Field | Content |
|---|---|
| Actor | Analyst; Viewer (for permitted report types) |
| Description | Produce PDF and CSV reports. |
| Preconditions | The relevant artefacts exist (validation run, model, comparison). |
| Main flow | 1. The actor opens *Reports → New*. 2. Chooses a type (data quality, model evaluation, school comparison, analysis summary) and its sources. 3. The system assembles the content, including version metadata, the synthetic-data declaration and limitations. 4. The system renders the PDF (and CSV tables). 5. Stores the report and offers a download. |
| Alternative flows | A1: re-download from the report history. |
| Exceptions | E1: a source artefact was deleted, so generation is blocked with an explanation. E2: rendering times out, so the job is retried once and then fails with a message. |
| Postconditions | The report is stored with metadata; an audit entry is written. |
