# Database Design (Conceptual and Logical)

DBMS: PostgreSQL ≥ 15. Dataset **contents** are stored as Parquet files (see [SYSTEM_ARCHITECTURE.md §3](SYSTEM_ARCHITECTURE.md#3-data-storage-strategy)). The database stores metadata, lineage, logs, models, predictions, reports, users and audit records.

## 1. Entity selection

| Entity | Needed? | Justification |
|---|---|---|
| users | ✔ | Authentication, RBAC, ownership, audit (FR-UA) |
| datasets | ✔ | Logical dataset container (FR-DM) |
| dataset_versions | ✔ | Immutable versions and lineage (FR-DM-07, NFR-INT-01) |
| dataset_shares | ✔ | Read-only sharing with Viewers (FR-UA-05) |
| validation_runs / validation_issues | ✔ | Persisted quality results (FR-DV-12) |
| cleaning_operations | ✔ | Cleaning log and lineage (FR-DC-09) |
| feature_definitions / feature_sets / feature_set_items | ✔ | Feature registry and leakage metadata (FR-FE-08) |
| models | ✔ | Model configuration, metrics, registry and versioning (FR-MT-09/10). A single table holds configuration plus results (1:1), avoiding an artificial split. |
| jobs | ✔ | Background job status (FR-MT-12) |
| prediction_runs / prediction_results | ✔ | Stored predictions for dashboards and comparison (FR-PR-07) |
| review_notes | ✔ | Human interpretation of flags (FR-CL-05) |
| reports | ✔ | Report history (FR-RP-09) |
| audit_logs | ✔ | Auditability (NFR-AUD-01) |
| *analysis_sessions* | ✗ | Not needed. The "active context" (selected dataset version, filters) is UI state stored in the browser. All analytical artefacts are already persisted with their inputs. Adding sessions would duplicate lineage. |
| *schools* | ✗ | School attributes live inside dataset versions, and they may differ between datasets. A separate table would duplicate data and need synchronisation. `school_id` appears in `prediction_results` as a natural key. |
| *chart_artefacts* | Deferred | Saved charts are stored as report assets; add only if a chart library feature is built. |

## 2. ER diagram

```mermaid
erDiagram
    USERS ||--o{ DATASETS : owns
    USERS ||--o{ DATASET_SHARES : "is granted"
    DATASETS ||--o{ DATASET_SHARES : "shared via"
    DATASETS ||--|{ DATASET_VERSIONS : has
    DATASET_VERSIONS |o--o{ DATASET_VERSIONS : "parent of"
    DATASET_VERSIONS ||--o{ VALIDATION_RUNS : "validated by"
    VALIDATION_RUNS ||--o{ VALIDATION_ISSUES : reports
    DATASET_VERSIONS ||--o{ CLEANING_OPERATIONS : "input to"
    DATASET_VERSIONS ||--o{ FEATURE_SETS : "basis of"
    FEATURE_SETS ||--|{ FEATURE_SET_ITEMS : contains
    FEATURE_DEFINITIONS ||--o{ FEATURE_SET_ITEMS : "used in"
    FEATURE_SETS ||--o{ MODELS : "trains"
    MODELS ||--o{ PREDICTION_RUNS : "used by"
    DATASET_VERSIONS ||--o{ PREDICTION_RUNS : "scored in"
    PREDICTION_RUNS ||--|{ PREDICTION_RESULTS : produces
    PREDICTION_RESULTS ||--o{ REVIEW_NOTES : "annotated by"
    USERS ||--o{ REVIEW_NOTES : writes
    USERS ||--o{ REPORTS : generates
    USERS ||--o{ JOBS : submits
    USERS ||--o{ AUDIT_LOGS : "performs"

    USERS {
        uuid id PK
        citext email UK
        text password_hash
        text full_name
        text role "analyst|viewer|admin"
        bool is_active
        timestamptz created_at
    }
    DATASETS {
        uuid id PK
        text name
        text description
        text source_note
        bool is_synthetic
        uuid owner_id FK
        uuid head_version_id FK
        timestamptz created_at
        timestamptz deleted_at "soft delete"
    }
    DATASET_SHARES {
        uuid dataset_id PK,FK
        uuid user_id PK,FK
        text permission "read"
        timestamptz granted_at
    }
    DATASET_VERSIONS {
        uuid id PK
        uuid dataset_id FK
        int version_no
        uuid parent_version_id FK
        text storage_uri
        char64 sha256
        int n_rows
        int n_cols
        jsonb column_profile
        text created_by_action "upload|cleaning|revert"
        uuid created_by FK
        timestamptz created_at
    }
    VALIDATION_RUNS {
        uuid id PK
        uuid version_id FK
        text status
        jsonb config
        jsonb quality_scores
        uuid started_by FK
        timestamptz started_at
        timestamptz finished_at
        text error_message
    }
    VALIDATION_ISSUES {
        bigint id PK
        uuid run_id FK
        text check_code
        text severity "error|warning|info"
        text column_name
        int affected_count
        jsonb sample_row_ids
        text recommendation
    }
    CLEANING_OPERATIONS {
        bigint id PK
        uuid input_version_id FK
        uuid output_version_id FK
        int sequence_no
        text op_type
        jsonb params
        text_array columns
        int rows_affected
        uuid performed_by FK
        timestamptz performed_at
    }
    FEATURE_DEFINITIONS {
        uuid id PK
        text name
        int def_version
        text formula
        text_array inputs
        text timing "pre_exam|post_exam"
        bool leakage_flag
        text description
    }
    FEATURE_SETS {
        uuid id PK
        uuid version_id FK
        jsonb null_counts
        uuid created_by FK
        timestamptz created_at
    }
    FEATURE_SET_ITEMS {
        uuid feature_set_id PK,FK
        uuid feature_definition_id PK,FK
    }
    MODELS {
        uuid id PK
        text task "regression|classification"
        text algorithm "linear_regression|logistic_regression"
        uuid feature_set_id FK
        text target
        jsonb target_definition
        text_array features
        jsonb preprocessing
        text split_strategy "group|temporal|random"
        int n_folds
        int seed
        jsonb hyperparameters
        numeric decision_threshold
        jsonb metrics
        jsonb baseline_metrics
        jsonb coefficients
        text artefact_uri
        jsonb library_versions
        text status
        bool is_active
        uuid created_by FK
        timestamptz created_at
    }
    JOBS {
        uuid id PK
        text job_type
        uuid entity_id
        text status
        int progress_pct
        text error_message
        uuid submitted_by FK
        timestamptz created_at
        timestamptz finished_at
    }
    PREDICTION_RUNS {
        uuid id PK
        uuid model_id FK
        uuid version_id FK
        jsonb summary
        uuid created_by FK
        timestamptz created_at
    }
    PREDICTION_RESULTS {
        bigint id PK
        uuid run_id FK
        text school_id
        smallint academic_year
        numeric predicted_score
        numeric probability
        smallint predicted_class
        numeric actual_value
        jsonb top_contributions
        bool extrapolation_flag
    }
    REVIEW_NOTES {
        bigint id PK
        bigint prediction_result_id FK
        uuid author_id FK
        text decision "monitor|investigate|no_action"
        text note
        timestamptz created_at
    }
    REPORTS {
        uuid id PK
        text report_type
        jsonb sources
        text storage_uri
        uuid generated_by FK
        timestamptz generated_at
    }
    AUDIT_LOGS {
        bigint id PK
        uuid user_id FK
        text action
        text entity_type
        text entity_id
        jsonb details
        inet ip_address
        timestamptz created_at
    }
```

*Figure 1. ER diagram.*

`text_array` in the diagram denotes PostgreSQL `text[]`; `char64` denotes `char(64)`.

## 3. Key constraints

| Table | Constraint |
|---|---|
| users | `UNIQUE(email)`; `CHECK(role IN ('analyst','viewer','admin'))` |
| dataset_versions | `UNIQUE(dataset_id, version_no)`; `CHECK(n_rows >= 0)`; `sha256` NOT NULL; rows are never updated after insert (enforced by trigger or permission revocation of UPDATE) |
| datasets | `head_version_id` FK `DEFERRABLE INITIALLY DEFERRED` (circular reference with versions) |
| validation_issues | `CHECK(severity IN ('error','warning','info'))` |
| cleaning_operations | `UNIQUE(output_version_id, sequence_no)` |
| feature_definitions | `UNIQUE(name, def_version)` |
| models | `CHECK(split_strategy IN ('group','temporal','random'))`; `CHECK(decision_threshold BETWEEN 0 AND 1)`; partial unique index `UNIQUE(task) WHERE is_active` scoped per dataset (via the feature set's dataset), so there is one active model per task per dataset |
| prediction_results | `CHECK(probability BETWEEN 0 AND 1)`; index on `(run_id, school_id, academic_year)`; index on `(run_id, probability DESC)` |
| All FKs | `ON DELETE RESTRICT`, except child detail tables (`validation_issues`, `prediction_results`, `feature_set_items`), which use `ON DELETE CASCADE` |

## 4. Data types — rationale

- `uuid` primary keys for externally exposed entities (non-guessable IDs in URLs). `bigint identity` for high-volume detail rows.
- `jsonb` for semi-structured, variable content (metrics, configurations, profiles) that is read as a whole and rarely filtered on internal keys. Add GIN indexes only if needed.
- `numeric` for model outputs shown to users; `timestamptz` everywhere (UTC).
- `citext` for case-insensitive email.

## 5. Normalisation

- The schema is in **3NF**. Every non-key attribute depends on the key, the whole key, and nothing but the key.
- Many-to-many relationships are resolved with junction tables (`dataset_shares`, `feature_set_items`).
- **Deliberate denormalisation:**
  1. `models.features` (text[]) duplicates feature-set membership. It preserves the exact feature list used even if definitions evolve (the reproducibility snapshot).
  2. `prediction_results.actual_value` copies the target from the dataset version, so comparisons can be queried without loading Parquet.

  Both are write-once snapshots, so update anomalies cannot occur.
- JSONB columns hold data that is not queried relationally. If a field becomes a frequent filter, it is promoted to a column.

## 6. Volume estimates (demonstration scale)

| Table | Rows (order of magnitude) |
|---|---|
| dataset_versions | 10–100 |
| validation_issues | 100s per run |
| prediction_results | 100k per run × tens of runs ≈ 10⁶ (indexed; prune old runs as needed) |
| audit_logs | 10³–10⁴ |

## 7. Migrations
Alembic is planned. Migrations will be created in Phase E, not in this pre-development package.
