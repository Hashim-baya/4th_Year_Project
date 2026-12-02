# System Analysis

## 1. Existing problem analysis

The *current* (as-is) process is described generically, because specific agency procedures **require verification** (see [PROBLEM_ANALYSIS.md](../01_project_initiation/PROBLEM_ANALYSIS.md)).

```mermaid
flowchart LR
    A[School returns /<br/>census data] --> B[Spreadsheet<br/>consolidation]
    B --> C[Manual checks<br/>ad hoc]
    C --> D[Pivot tables /<br/>simple charts]
    D --> E[Narrative report]
    E --> F[Allocation decision]
    C -.->|errors missed| D
    B -.->|versions overwritten| B
```

*Figure 1. Existing problem analysis.*

| Problem | Effect | Addressed by |
|---|---|---|
| Manual consolidation and cleaning | Slow; errors undetected; not reproducible | Validation engine, logged cleaning, versioning |
| No systematic data-quality assessment | Decisions based on flawed data | Validation report, quality scores |
| Limited analysis (simple averages) | Disparities and relationships hidden | EDA, disparity metrics, regression |
| No forward-looking risk identification | Support is reactive | Logistic Regression risk flags |
| Results not traceable | Hard to justify or audit decisions | Audit log, version metadata in reports |
| Over-simplified causal reading | Misallocation risk | Explainability, limitations notices, decision-support framing |

## 2. Proposed system analysis

### 2.1 Overview
SPRAAS is a guided analytics workbench. Each dataset moves through a pipeline of stages. Every stage produces persisted, versioned artefacts (dataset versions, validation runs, cleaning logs, feature sets, models, prediction runs, reports) that later stages consume.

### 2.2 Functional decomposition

```mermaid
flowchart TB
    S[SPRAAS] --> DM[Dataset management]
    S --> DQ[Data quality]
    DQ --> DV[Validation]
    DQ --> DC[Cleaning]
    S --> AN[Analytics]
    AN --> EDA[EDA & disparity]
    AN --> FE[Feature engineering]
    S --> ML[Machine learning]
    ML --> MT[Training & evaluation]
    ML --> PR[Prediction]
    ML --> CL[Classification]
    S --> DS[Decision support]
    DS --> CP[Comparison]
    DS --> DB[Dashboard]
    DS --> RP[Reporting]
    S --> AD[Administration]
    AD --> UA[Users, roles, audit]
```

*Figure 2. Functional decomposition.*

### 2.3 Intended users
Analysts (primary), Viewers (consumers) and Administrators. See §3.

### 2.4 Key business rules
| ID | Rule |
|---|---|
| BR-01 | An uploaded version is immutable; all changes create new versions. |
| BR-02 | Target-derived columns can never be model inputs for either target. |
| BR-03 | Default model evaluation uses group-aware splitting on `school_id`. |
| BR-04 | The underperformance definition is fixed before model training and stored with each model. |
| BR-05 | Model outputs are labelled advisory ("flagged for review"); no automatic allocation. |
| BR-06 | Synthetic datasets retain their synthetic label in all outputs. |
| BR-07 | Outliers are never deleted automatically. |
| BR-08 | Rows with a missing target are excluded from supervised training, not imputed (by default). |

## 3. User roles

Kept minimal on purpose: three roles cover all stakeholder needs (see the [stakeholder analysis](../01_project_initiation/STAKEHOLDER_ANALYSIS.md#4-user-roles-derived-from-the-analysis)).

| Capability | Analyst | Viewer | Administrator |
|---|---|---|---|
| Upload, delete own datasets | ✔ | — | ✔ (delete any) |
| Validate, clean, version | ✔ | — | — |
| EDA, comparison, dashboard | ✔ | ✔ (shared datasets) | — |
| Feature engineering, training, evaluation | ✔ | view only | — |
| Run predictions and classification | ✔ | view stored runs | — |
| Generate and download reports | ✔ | ✔ (shared) | — |
| Share datasets | ✔ (own) | — | ✔ |
| Manage users and roles; view audit log | — | — | ✔ |

A user holds exactly one role. Administrators are not analytical super-users, which keeps duties separate.

## 4. Use cases
See [USE_CASES.md](../04_requirements/USE_CASES.md) (UC-01 to UC-13) and the use case diagram in [UML_DIAGRAMS.md](../06_system_design/UML_DIAGRAMS.md).

## 5. Data requirements analysis

| Entity (conceptual) | Key attributes | Source |
|---|---|---|
| School-year observation | 61 columns (identification, enrollment, teachers, infrastructure, materials, finance, derived, performance, target) | Uploaded CSV |
| Dataset / version | name, hash, lineage, row count | System |
| Validation issue | check, severity, column, count, sample rows | System |
| Cleaning operation | type, params, rows affected | User and system |
| Feature definition | formula, inputs, timing, leakage flag | System (seeded) |
| Model | type, features, params, split, metrics | System |
| Prediction | model, version, school_id, year, value or probability | System |
| Report | type, sources, file | System |

The logical design is in [DATABASE_DESIGN.md](../06_system_design/DATABASE_DESIGN.md).

## 6. Constraints and quality concerns that shape the design
- **Performance:** about 100k-row files must be profiled interactively, so vectorised pandas, cached profiles and Parquet storage for versions are used.
- **Reproducibility:** every artefact stores seeds, versions and parameters.
- **Explainability:** only linear models are deployable; coefficients and contributions are surfaced.
- **Security:** untrusted file uploads; role-based access control.
