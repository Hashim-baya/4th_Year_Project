# System Workflow

## 1. End-to-end workflow

```mermaid
flowchart LR
    U([Upload]) --> V{Validate}
    V -->|issues| C[Clean]
    C -->|new version| V
    V -->|acceptable quality| E[EDA]
    E --> F[Feature<br/>engineering]
    F --> T[Model<br/>training]
    T --> EV{Evaluate}
    EV -->|not acceptable| F
    EV -->|acceptable → mark active| P[Predict<br/>scores]
    EV --> K[Classify<br/>risk]
    P --> CMP[Compare<br/>schools]
    K --> CMP
    CMP --> R[Report]
    E --> R
    V --> R
    EV --> R
    E -.->|data problem found| C
    T -.->|leakage/collinearity warning| F
```

*Figure 1. End-to-end workflow.*

## 2. Stage descriptions

| # | Stage | Input | Output (persisted) | Gate to continue |
|---|---|---|---|---|
| 1 | Upload | CSV file | Dataset + version 1 (immutable) | File accepted |
| 2 | Validation | Dataset version | Validation run + issues + quality scores | No *Error*-severity issue in columns needed for analysis (or a documented decision to proceed) |
| 3 | Cleaning | Version *v*, operations | Version *v+1*, cleaning log | Re-validation shows the issues resolved or accepted |
| 4 | EDA | Version | Statistics, charts (optional saved artefacts) | Analyst understands distributions and relationships |
| 5 | Feature engineering | Cleaned version | Feature set | Required features computed; null counts acceptable |
| 6 | Model training | Feature set, configuration | Model version + metrics | Job succeeded |
| 7 | Evaluation | Model version(s) | Active model selection | Beats the baseline; no leakage warnings unresolved; limitations reviewed |
| 8 | Prediction | Active LR model + version | Prediction run | — |
| 9 | Classification | Active LogR model + version | Classification run + review notes | — |
| 10 | Comparison | Version ± prediction runs | Optional report section | — |
| 11 | Reporting | Any artefacts | PDF/CSV report | — |

## 3. Revisiting earlier stages

The workflow is **iterative, not linear**. Revisiting never destroys earlier artefacts:

| Situation | Path back | What happens to downstream artefacts |
|---|---|---|
| EDA reveals implausible values | EDA → Cleaning | A new version is created. Existing features and models remain linked to the old version and are marked "based on an earlier version". |
| Model shows leakage or collinearity warnings | Training → Feature engineering | A new feature set is created; old models are retained for comparison. |
| Poor model performance | Evaluation → Features / Cleaning | As above. |
| New year of data arrives | Upload (new dataset) | Existing models can predict on it; a temporal evaluation is recommended. |
| Wrong cleaning decision | Cleaning → revert to an earlier version | A head pointer moves; nothing is deleted. |

The UI shows a **pipeline status bar** for the active dataset: ✔ validated, ✔ cleaned (vN), ✔ features, ✔ model, ⚠ stale (built on an older version).

## 4. Swimlane view (who does what)

```mermaid
sequenceDiagram
    actor An as Analyst
    participant UI as Web UI
    participant API as API & services
    participant St as Storage (DB + files)
    actor Vw as Viewer
    An->>UI: upload CSV
    UI->>API: POST /datasets
    API->>St: save version 1 + metadata
    An->>UI: validate, clean (iterate)
    UI->>API: validation / cleaning requests
    API->>St: runs, logs, version N
    An->>UI: EDA, features, train, evaluate
    API->>St: feature set, model versions
    An->>UI: set active models, run predictions
    API->>St: prediction & classification runs
    An->>UI: generate report, share dataset
    Vw->>UI: open dashboard / comparison / report
    UI->>API: GET (read-only)
    API->>St: read artefacts
```

*Figure 2. Swimlane view (who does what).*
