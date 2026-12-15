# UML Diagrams

Mermaid has no native use case diagram, so §1 is given in **PlantUML** (canonical) with a Mermaid approximation. All other diagrams are Mermaid.

## 1. Use case diagram

```plantuml
@startuml
left to right direction
actor Analyst
actor Viewer
actor Administrator
rectangle "School Performance & Resource Allocation Analytics System" {
  usecase "UC-01 Upload dataset" as UC1
  usecase "UC-02 Validate dataset" as UC2
  usecase "UC-03 Review validation results" as UC3
  usecase "UC-04 Clean dataset" as UC4
  usecase "UC-05 Conduct EDA" as UC5
  usecase "UC-06 Engineer features" as UC6
  usecase "UC-07 Train Linear Regression" as UC7
  usecase "UC-08 Train Logistic Regression" as UC8
  usecase "UC-09 Evaluate models" as UC9
  usecase "UC-10 Predict performance" as UC10
  usecase "UC-11 Classify underperforming schools" as UC11
  usecase "UC-12 Compare schools" as UC12
  usecase "UC-13 Generate reports" as UC13
  usecase "Manage users & roles" as UCA
  usecase "View audit log" as UCB
  usecase "Authenticate" as AUTH
}
Analyst --> UC1
Analyst --> UC2
Analyst --> UC3
Analyst --> UC4
Analyst --> UC5
Analyst --> UC6
Analyst --> UC7
Analyst --> UC8
Analyst --> UC9
Analyst --> UC10
Analyst --> UC11
Analyst --> UC12
Analyst --> UC13
Viewer --> UC3
Viewer --> UC5
Viewer --> UC9
Viewer --> UC12
Viewer --> UC13
Administrator --> UCA
Administrator --> UCB
UC1 ..> UC2 : <<include>> (optional auto-run)
UC4 ..> UC2 : <<include>> re-validation
UC7 ..> UC6 : <<include>>
UC8 ..> UC6 : <<include>>
UC10 ..> UC9 : <<extend>> uses active model
UC11 ..> UC9 : <<extend>> uses active model
UC1 ..> AUTH : <<include>>
@enduml
```

*Figure 1. Use case diagram (PlantUML).*

Mermaid approximation:

```mermaid
flowchart LR
    An([Analyst]) --- U1[UC-01 Upload] & U2[UC-02 Validate] & U4[UC-04 Clean] & U6[UC-06 Features] & U7[UC-07 Train LR] & U8[UC-08 Train LogR] & U10[UC-10 Predict] & U11[UC-11 Classify]
    An --- U3[UC-03 Review validation] & U5[UC-05 EDA] & U9[UC-09 Evaluate] & U12[UC-12 Compare] & U13[UC-13 Reports]
    Vw([Viewer]) --- U3 & U5 & U9 & U12 & U13
    Ad([Administrator]) --- UA[Manage users & roles] & UB[View audit log]
```

*Figure 2. Use case diagram (Mermaid approximation).*

## 2. Activity diagram — complete analytical workflow

```mermaid
flowchart TD
    s((●)) --> up[Upload CSV]
    up --> chk{File valid?}
    chk -- no --> err[Show error] --> s2((◉))
    chk -- yes --> val[Validate]
    val --> q{Errors?}
    q -- yes --> cl[Clean → new version] --> val
    q -- no --> eda[EDA]
    eda --> back{Data issue found?}
    back -- yes --> cl
    back -- no --> fe[Engineer features]
    fe --> fork{{fork}}
    fork --> lr[Train Linear Regression]
    fork --> lg[Train Logistic Regression]
    lr --> join{{join}}
    lg --> join
    join --> ev[Evaluate vs baselines]
    ev --> acc{Acceptable?}
    acc -- no --> fe
    acc -- yes --> act[Mark models active]
    act --> pr[Predict scores] & cf[Classify risk]
    pr --> cmp[Compare schools]
    cf --> cmp
    cmp --> rep[Generate report]
    rep --> e((◉))
```

*Figure 3. Activity diagram — complete analytical workflow.*

## 3. Sequence diagram — dataset upload and validation

```mermaid
sequenceDiagram
    autonumber
    actor A as Analyst
    participant UI as Next.js UI
    participant API as FastAPI /datasets
    participant DS as DatasetService
    participant FS as FileStore
    participant DB as PostgreSQL
    participant VS as ValidationService
    participant VC as Validation core

    A->>UI: choose file + metadata
    UI->>API: POST /api/v1/datasets (multipart)
    API->>API: auth + role check, size/type check
    API->>DS: create_dataset(file, meta, user)
    DS->>DS: parse CSV (sandboxed), detect encoding/delimiter, PII-column scan
    alt parse or PII failure
        DS-->>API: ValidationError
        API-->>UI: 422 {error}
        UI-->>A: show reason
    else ok
        DS->>FS: write version_1.parquet (+ SHA-256)
        DS->>DB: INSERT dataset, dataset_version, audit_log
        DS-->>API: dataset + version summary
        API-->>UI: 201 Created
        UI-->>A: inspection view
    end
    A->>UI: click Validate
    UI->>API: POST /api/v1/versions/{vid}/validations
    API->>VS: start_validation(vid, config)
    VS->>DB: INSERT validation_run(status=running)
    VS-->>API: run_id
    API-->>UI: 202 Accepted {run_id}
    VS->>FS: read version parquet
    VS->>VC: run checks(df, schema, config)
    VC-->>VS: issues + quality scores
    VS->>DB: INSERT validation_issues, UPDATE run(status=completed)
    loop poll every 2 s (or SSE)
        UI->>API: GET /api/v1/validations/{run_id}
        API-->>UI: status / results
    end
    UI-->>A: validation summary & issue list
```

*Figure 4. Sequence diagram — dataset upload and validation.*

## 4. Sequence diagram — model training

```mermaid
sequenceDiagram
    autonumber
    actor A as Analyst
    participant UI as UI
    participant API as FastAPI /models
    participant MS as ModelService
    participant J as JobRunner
    participant FE as Feature core
    participant ML as Modelling core (sklearn)
    participant FS as FileStore
    participant DB as PostgreSQL

    A->>UI: configure task, features, split, CV, params
    UI->>API: POST /api/v1/models (config)
    API->>MS: validate_config(config)
    MS->>MS: leakage guard (block target-derived features), check feature set exists
    alt invalid config
        MS-->>API: 422 with reasons
        API-->>UI: error
    else valid
        MS->>DB: INSERT model(status=queued), jobs row
        MS->>J: enqueue train(model_id)
        API-->>UI: 202 {model_id}
        J->>FS: load version parquet
        J->>FE: build features (registry definitions)
        J->>ML: make pipeline (impute→scale→encode→estimator)
        J->>ML: GroupKFold CV / temporal split (seeded)
        ML-->>J: fold metrics, baseline metrics
        J->>ML: fit final model on full training partition, evaluate hold-out
        ML-->>J: metrics, coefficients, (CIs, VIF)
        J->>FS: save model.joblib
        J->>DB: UPDATE model(status=succeeded, metrics JSONB, metadata), audit_log
    end
    UI->>API: GET /api/v1/models/{model_id}
    API-->>UI: status + metrics
    UI-->>A: evaluation page
```

*Figure 5. Sequence diagram — model training.*

## 5. Sequence diagram — prediction and classification

```mermaid
sequenceDiagram
    autonumber
    actor U as Analyst/Viewer
    participant UI as UI
    participant API as FastAPI /predictions
    participant PS as PredictionService
    participant FS as FileStore
    participant DB as PostgreSQL

    U->>UI: select dataset version + model (or active model)
    UI->>API: POST /api/v1/predictions {version_id, model_id}
    API->>PS: run_prediction(...)
    PS->>DB: load model metadata (features, task, threshold)
    PS->>FS: load model.joblib + version parquet
    PS->>PS: check required features, compute features, extrapolation check
    alt missing features
        PS-->>API: 422 missing columns
    else ok
        PS->>PS: predict (score) or predict_proba + threshold (class)
        PS->>DB: INSERT prediction_run, bulk INSERT prediction_results
        PS-->>API: run summary
        API-->>UI: 201 {run_id, summary}
        UI->>API: GET /api/v1/predictions/{run_id}/results?page=1&sort=-probability
        API-->>UI: paginated results + metrics + limitations text
        UI-->>U: ranked list / predicted vs actual
    end
```

*Figure 6. Sequence diagram — prediction and classification.*

## 6. Component diagram

```mermaid
flowchart LR
    subgraph Client
        WebUI["«component» Web UI"]
        Charts["«component» Chart library (Plotly.js)"]
        ApiClient["«component» API client"]
        WebUI --> Charts
        WebUI --> ApiClient
    end
    subgraph Server
        Gateway["«component» REST API (FastAPI)"]
        Auth["«component» Auth & RBAC"]
        DatasetC["«component» Dataset management"]
        QualityC["«component» Data quality (validation + cleaning)"]
        AnalyticsC["«component» Analytics (EDA, features)"]
        MLC["«component» ML (training, evaluation, prediction)"]
        DecisionC["«component» Decision support (compare, dashboard)"]
        ReportC["«component» Reporting (PDF/CSV)"]
        JobC["«component» Job runner"]
        StoreC["«component» Persistence adapters"]
    end
    DB[("«datastore» PostgreSQL")]
    Files[("«datastore» File storage")]

    ApiClient -- "REST/JSON (IApi)" --> Gateway
    Gateway --> Auth
    Gateway --> DatasetC & QualityC & AnalyticsC & MLC & DecisionC & ReportC
    QualityC --> DatasetC
    AnalyticsC --> DatasetC
    MLC --> AnalyticsC
    DecisionC --> MLC
    ReportC --> QualityC & MLC & DecisionC
    MLC --> JobC
    QualityC --> JobC
    DatasetC & QualityC & AnalyticsC & MLC & DecisionC & ReportC & Auth --> StoreC
    StoreC --> DB
    StoreC --> Files
```

*Figure 7. Component diagram.*

## 7. Class diagram (domain and analytics core)

```mermaid
classDiagram
    direction LR
    class User {
      +UUID id
      +str email
      +Role role
      +bool is_active
    }
    class Dataset {
      +UUID id
      +str name
      +bool is_synthetic
      +UUID owner_id
      +UUID head_version_id
      +share(user, permission)
    }
    class DatasetVersion {
      +UUID id
      +int version_no
      +str sha256
      +str storage_uri
      +int n_rows
      +int n_cols
      +UUID parent_version_id
      +load() DataFrame
    }
    class ValidationRun {
      +UUID id
      +RunStatus status
      +dict quality_scores
      +run(df, schema, config)
    }
    class ValidationIssue {
      +str check_code
      +Severity severity
      +str column
      +int affected_count
      +list sample_rows
    }
    class CleaningOperation {
      <<abstract>>
      +str op_type
      +dict params
      +preview(df) PreviewResult
      +apply(df) DataFrame
    }
    class ImputeOperation
    class StandardiseCategoryOperation
    class DeduplicateOperation
    class TypeCorrectionOperation
    class OutlierActionOperation
    class FeatureDefinition {
      +str name
      +str formula
      +list inputs
      +str availability_timing
      +bool leakage_flag
      +compute(df) Series
    }
    class FeatureSet {
      +UUID id
      +list feature_ids
    }
    class ModelConfig {
      +Task task
      +str target
      +list features
      +SplitStrategy split
      +int folds
      +int seed
      +dict hyperparams
      +float threshold
    }
    class TrainedModel {
      +UUID id
      +ModelStatus status
      +dict metrics
      +dict coefficients
      +bool is_active
      +predict(df)
    }
    class PredictionRun {
      +UUID id
      +UUID model_id
      +UUID version_id
    }
    class PredictionResult {
      +str school_id
      +int academic_year
      +float predicted_score
      +float probability
      +int predicted_class
      +float actual
    }
    class Report {
      +ReportType type
      +str storage_uri
      +dict sources
    }
    class AuditLog {
      +str action
      +str entity
      +datetime at
    }

    User "1" --> "*" Dataset : owns
    Dataset "1" *-- "1..*" DatasetVersion
    DatasetVersion "0..1" <-- "*" DatasetVersion : parent
    DatasetVersion "1" --> "*" ValidationRun
    ValidationRun "1" *-- "*" ValidationIssue
    DatasetVersion "1" --> "*" CleaningOperation : produced child via
    CleaningOperation <|-- ImputeOperation
    CleaningOperation <|-- StandardiseCategoryOperation
    CleaningOperation <|-- DeduplicateOperation
    CleaningOperation <|-- TypeCorrectionOperation
    CleaningOperation <|-- OutlierActionOperation
    FeatureSet "*" o-- "*" FeatureDefinition
    DatasetVersion "1" --> "*" FeatureSet
    TrainedModel "1" *-- "1" ModelConfig
    FeatureSet "1" --> "*" TrainedModel
    TrainedModel "1" --> "*" PredictionRun
    PredictionRun "1" *-- "*" PredictionResult
    User "1" --> "*" Report
    User "1" --> "*" AuditLog
```

*Figure 8. Class diagram (domain and analytics core).*
