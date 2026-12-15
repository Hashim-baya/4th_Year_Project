# API Specification (Proposed — not implemented)

**Base URL:** `/api/v1` · **Format:** JSON (UTF-8), except file upload (multipart) and downloads · **Auth:** bearer or httpOnly-cookie JWT · **IDs:** UUID
**Error envelope:** `{"error": {"code": "STRING_CODE", "message": "human readable", "details": {...}}}`
**Common errors:** `401 UNAUTHENTICATED`, `403 FORBIDDEN` (role or ownership), `404 NOT_FOUND`, `409 CONFLICT`, `413 PAYLOAD_TOO_LARGE`, `422 VALIDATION_ERROR`, `429 RATE_LIMITED`, `500 INTERNAL_ERROR`.
**Pagination:** `?page=1&page_size=50` (max 500) → `{"items": [...], "page": 1, "page_size": 50, "total": N}`.
**Long-running operations** return `202 Accepted` with a `job_id` or `run_id`. Poll the status endpoint (or use SSE `/jobs/{id}/events`, Could).

Role abbreviations: **A** = Analyst, **V** = Viewer, **Ad** = Administrator.

## 1. Authentication and users

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Login | POST | `/auth/login` | Obtain tokens | `{email, password}` | `{access_token, user}` + refresh cookie | Email format; rate limit of 5 per minute per IP | 401, 429 | public |
| Refresh | POST | `/auth/refresh` | Renew access token | refresh cookie | `{access_token}` | Token valid, not revoked | 401 | any |
| Logout | POST | `/auth/logout` | Revoke refresh token | — | 204 | — | — | any |
| Me | GET | `/users/me` | Current user | — | user | — | 401 | any |
| List users | GET | `/users` | Admin list | paging, `role`, `q` | page of users | — | 403 | Ad |
| Create user | POST | `/users` | Create account | `{email, full_name, role, temp_password}` | user | Unique email; password policy (≥ 12 characters) | 409, 422 | Ad |
| Update user | PATCH | `/users/{id}` | Change role or deactivate | `{role?, is_active?}` | user | Cannot deactivate the last admin | 409, 422 | Ad |
| Audit log | GET | `/audit-logs` | View audit trail | filters: user, action, from, to | page | Date range ≤ 1 year | 403 | Ad |

## 2. Dataset management

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Upload dataset | POST | `/datasets` | Create dataset + version 1 | multipart: `file`, `name`, `description?`, `source_note?`, `is_synthetic` | `{dataset, version}` 201 | `.csv` extension; MIME text/csv or text/plain; ≤ 50 MB; parseable; header present; unique column names; PII scan | 413, 422 (`CSV_PARSE_ERROR`, `PII_COLUMN_DETECTED`, `DUPLICATE_COLUMNS`), 409 (`DUPLICATE_HASH` warning when `?allow_duplicate=false`) | A |
| List datasets | GET | `/datasets` | Own and shared datasets | paging, `q`, `sort` | page | — | — | A, V |
| Get dataset | GET | `/datasets/{id}` | Metadata + versions | — | dataset with versions | Access check | 403, 404 | A, V |
| Update metadata | PATCH | `/datasets/{id}` | Edit name/description | `{name?, description?}` | dataset | Owner only | 403, 422 | A |
| Delete dataset | DELETE | `/datasets/{id}` | Soft delete | — | 204 | Blocked if an active model depends on it, unless `?force=true` | 403, 409 | A (owner), Ad |
| Share dataset | PUT | `/datasets/{id}/shares/{user_id}` | Grant read access | — | 204 | Owner only; target user exists | 403, 404 | A |
| Revoke share | DELETE | `/datasets/{id}/shares/{user_id}` | Remove access | — | 204 | Owner only | 403 | A |
| Get version | GET | `/versions/{vid}` | Version metadata + column profile | — | version | Access check | 404 | A, V |
| Preview rows | GET | `/versions/{vid}/rows` | Paginated data preview | paging, `columns?`, `filter?` | page of rows | page_size ≤ 500 | 422 | A, V |
| Download version | GET | `/versions/{vid}/download` | CSV export | — | `text/csv` stream | CSV-injection-safe | 404 | A, V |
| Map columns | POST | `/versions/{vid}/column-mapping` | Rename to canonical schema → new version | `{mapping: {source: target}}` | new version | Targets must exist in the schema; no duplicates | 422 | A |
| Revert head | POST | `/datasets/{id}/head` | Set head to an earlier version | `{version_id}` | dataset | Version belongs to the dataset | 404, 422 | A |
| Lineage | GET | `/datasets/{id}/lineage` | Version graph + operations | — | `{nodes, edges}` | — | — | A, V |

## 3. Validation

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Start validation | POST | `/versions/{vid}/validations` | Run checks | `{iqr_multiplier?=1.5, mad_threshold?=3.5, outlier_group_by?, checks?}` | 202 `{run_id}` | Parameter ranges (IQR 0.5–5) | 404, 422 | A |
| Get validation run | GET | `/validations/{run_id}` | Status + summary | — | `{status, quality_scores, counts_by_severity}` | — | 404 | A, V |
| List issues | GET | `/validations/{run_id}/issues` | Issue list | filters: severity, column, check; paging | page of issues | — | 404 | A, V |
| Issue samples | GET | `/validations/{run_id}/issues/{issue_id}/rows` | Sample offending rows | `limit ≤ 100` | rows | — | 404 | A, V |
| Category suggestions | GET | `/validations/{run_id}/category-suggestions` | Proposed canonical mappings | `column` | `[{value, suggestion, score, count}]` | Column categorical | 422 | A |
| Export validation | GET | `/validations/{run_id}/export` | CSV/PDF | `format=csv|pdf` | file | — | 404 | A, V |

## 4. Cleaning

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| List operation types | GET | `/cleaning/operations` | Catalogue + parameter schemas | — | `[{op_type, params_schema}]` | — | — | A |
| Preview operation | POST | `/versions/{vid}/cleaning/preview` | Dry run | `{op_type, columns, params}` | `{rows_affected, before_sample, after_sample, warnings}` | Op valid for the column type; params match the schema | 422 (`INVALID_OPERATION`) | A |
| Commit operations | POST | `/versions/{vid}/cleaning/commit` | Apply an ordered list → new version | `{operations: [...], message}` | 201 `{new_version, log}` | Each op previewed or valid; confirmation flag if > 20% of rows dropped | 409 (`HEAD_MOVED`: base is not head), 422 | A |
| Cleaning log | GET | `/versions/{vid}/cleaning/log` | Operations that produced the version | — | list | — | 404 | A, V |
| Compare versions | GET | `/versions/compare` | Before/after | `a`, `b` version IDs | `{row_delta, null_delta, stats_delta}` | Same dataset | 422 | A, V |
| Export recipe | GET | `/versions/{vid}/cleaning/recipe` | JSON recipe | — | JSON | — | 404 | A |
| Apply recipe | POST | `/versions/{vid}/cleaning/recipe` | Apply a recipe | recipe JSON | new version | Columns exist | 422 | A |

Operation types: `drop_duplicates`, `resolve_key_conflicts`, `impute`, `drop_rows_missing`, `add_missing_indicator`, `parse_numeric`, `nullify_tokens`, `standardise_category`, `normalise_binary`, `normalise_school_id`, `normalise_year`, `outlier_action`, `recompute_derived`, `nullify_inconsistent`.

## 5. EDA

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Summary statistics | GET | `/versions/{vid}/eda/summary` | Numeric and categorical summaries | `columns?`, `filters?` | `{numeric: [...], categorical: [...]}` | Columns exist | 422 | A, V |
| Distribution | GET | `/versions/{vid}/eda/distribution` | Histogram or box data | `column`, `bins?`, `group_by?`, `filters?` | binned counts / quartiles | Numeric column for histogram; bins 5–100 | 422 | A, V |
| Frequencies | GET | `/versions/{vid}/eda/frequencies` | Category counts | `column`, `top_n?` | counts | — | 422 | A, V |
| Missingness | GET | `/versions/{vid}/eda/missing` | Missing-value analysis | — | per column + pattern summary | — | — | A, V |
| Correlation | GET | `/versions/{vid}/eda/correlation` | Correlation matrix | `method=pearson|spearman`, `columns?` | matrix | ≤ 40 columns | 422 | A, V |
| Scatter | GET | `/versions/{vid}/eda/scatter` | Sampled points + trend | `x`, `y`, `color_by?`, `sample?≤5000` | points, fit line | Numeric x, y | 422 | A, V |
| Group comparison | GET | `/versions/{vid}/eda/groups` | Stats by group | `metric`, `group_by`, `filters?` | table | group_by categorical | 422 | A, V |
| Disparity | GET | `/versions/{vid}/eda/disparity` | P90/P10, CV, gaps | `metric`, `group_by?` | metrics | Metric numeric, positive for ratios | 422 | A, V |
| Trends | GET | `/versions/{vid}/eda/trends` | Year trends | `metric`, `group_by?` | series | — | 422 | A, V |

**Chart export (FR-EDA-10, FR-RP-07) has no dedicated endpoint, by design.** PNG/SVG export happens in the browser, using the charting library's image export (Plotly). To add a chart to a report, the client passes the chart's *specification* (endpoint, parameters and dataset version) in `sources.charts` of `POST /reports`. The server then re-renders the chart from the stored data. Rendering from data rather than from an uploaded image keeps every report figure reproducible and tied to a dataset version. The endpoint count (70) is unchanged.

## 6. Feature engineering

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| List feature definitions | GET | `/features/definitions` | Registry | — | definitions (formula, inputs, timing, leakage_flag) | — | — | A, V |
| Create definition version | POST | `/features/definitions` | e.g., new infrastructure weights | `{name, formula_spec, inputs, timing}` | definition | Formula from the allowed operation set (no arbitrary code); weights sum to 100 | 422 | A |
| Preview features | POST | `/versions/{vid}/features/preview` | Compute without saving | `{feature_ids}` | stats, null counts, warnings | Inputs present | 422 (`MISSING_INPUTS`) | A |
| Create feature set | POST | `/versions/{vid}/feature-sets` | Compute and save | `{feature_ids}` | 201 feature set | As above | 422 | A |
| Get feature set | GET | `/feature-sets/{fsid}` | Details | — | feature set | — | 404 | A, V |

## 7. Model training and evaluation

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Train model | POST | `/models` | Queue training | `{task, feature_set_id, target, features, preprocessing, split:{strategy, test_size, temporal_cutoff?}, n_folds, seed, hyperparameters, class_weight?, threshold_policy?}` | 202 `{model_id, job_id}` | Leakage guard (`TARGET_LEAKAGE` if a target-derived feature is chosen); random split requires `acknowledge_leakage_risk=true`; ≥ 1,000 labelled rows; n_folds 3–10 | 422 | A |
| Get model | GET | `/models/{id}` | Config + status + metrics | — | model | — | 404 | A, V |
| List models | GET | `/models` | Registry | filters: task, dataset, status | page | — | — | A, V |
| Evaluation detail | GET | `/models/{id}/evaluation` | Curves, residuals, confusion matrix, subgroup metrics | `subgroup_by?` | evaluation payload | Model succeeded | 409 (`MODEL_NOT_READY`) | A, V |
| Compare models | GET | `/models/compare` | Side by side | `ids=…` (2–5) | table | Same task | 422 | A, V |
| Activate model | POST | `/models/{id}/activate` | Mark active | — | model | Status succeeded; same dataset lineage | 409 | A |
| Save threshold | POST | `/models/{id}/threshold` | New configuration with threshold | `{threshold, rationale}` | new model version | 0 < t < 1; classification only | 422 | A |
| Job status | GET | `/jobs/{job_id}` | Progress | — | `{status, progress_pct, error}` | — | 404 | A |

## 8. Prediction and classification

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Batch prediction | POST | `/predictions` | Score a version | `{model_id?: default active, version_id}` | 201 `{run_id, summary}` | Required features present; task-specific | 422 (`MISSING_FEATURES`), 409 (`NO_ACTIVE_MODEL`) | A |
| Single prediction | POST | `/predictions/single` | What-if | `{model_id, features: {...}}` | `{prediction, probability?, contributions, extrapolation_warnings}` | Types and ranges per feature | 422 | A |
| Get run | GET | `/predictions/{run_id}` | Summary + metrics + limitations text | — | run | — | 404 | A, V |
| Results | GET | `/predictions/{run_id}/results` | Paginated results | paging, `sort`, `filters`, `threshold?` (what-if, classification) | page + confusion matrix at the threshold | 0 < threshold < 1 | 422 | A, V |
| Review note | POST | `/prediction-results/{rid}/notes` | Record a human decision | `{decision, note}` | note | Decision enum; note ≤ 2,000 characters | 422 | A |
| Export results | GET | `/predictions/{run_id}/export` | CSV | — | file | Injection-safe | 404 | A, V |

## 9. School comparison and dashboard

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Search schools | GET | `/versions/{vid}/schools` | Autocomplete | `q`, `limit ≤ 20` | `[{school_id, school_name, county}]` | — | — | A, V |
| Compare schools | POST | `/versions/{vid}/compare/schools` | Comparison table | `{school_ids (2–10), year, indicators?, prediction_run_ids?}` | table + normalised values + peer medians | 2–10 IDs; year in data | 422 | A, V |
| School trend | GET | `/versions/{vid}/schools/{school_id}/trend` | Multi-year indicators | `indicators` | series | — | 404 | A, V |
| Compare groups | GET | `/versions/{vid}/compare/groups` | County or region comparison | `group_by`, `indicators`, `year?` | table | — | 422 | A, V |
| Dashboard | GET | `/versions/{vid}/dashboard` | KPI bundle | `filters?` | `{dataset_stats, performance, resources, disparities, risk, model_metrics, quality}` | — | 404 | A, V |

## 10. Reporting

| Name | Method | Route | Purpose | Input | Output | Validation | Errors | Roles |
|---|---|---|---|---|---|---|---|---|
| Generate report | POST | `/reports` | Build PDF (+ CSV) | `{type: data_quality|model_evaluation|school_comparison|analysis_summary, sources: {...}, title}` | 202 `{report_id, job_id}` | Sources exist and are accessible | 404, 422 | A, V (for permitted types) |
| List reports | GET | `/reports` | History | paging | page | — | — | A, V |
| Download report | GET | `/reports/{id}/download` | File | `format=pdf|csv|zip` | file | — | 404, 409 (not ready) | A, V |

## 11. Example payloads

**POST /models** (Logistic Regression)
```json
{
  "task": "classification",
  "feature_set_id": "6f1c…",
  "target": "underperformance_status",
  "features": ["pupil_teacher_ratio", "textbook_to_pupil_ratio", "pupils_per_classroom",
               "trained_teacher_ratio", "infrastructure_score", "teacher_availability",
               "log_funding_per_pupil", "school_ownership", "urban_rural", "education_level", "region"],
  "preprocessing": {"numeric_impute": "median", "scale": "standard", "categorical": "one_hot"},
  "split": {"strategy": "group", "group_column": "school_id", "test_size": 0.2},
  "n_folds": 5, "seed": 42,
  "hyperparameters": {"C": 1.0, "max_iter": 2000},
  "class_weight": "balanced",
  "threshold_policy": {"type": "target_recall", "value": 0.80}
}
```

**422 leakage error**
```json
{"error": {"code": "TARGET_LEAKAGE",
           "message": "Feature 'performance_category' is derived from the target and cannot be used.",
           "details": {"blocked_features": ["performance_category"]}}}
```

The OpenAPI document will be generated by FastAPI during implementation. This table is the design contract it must satisfy.
