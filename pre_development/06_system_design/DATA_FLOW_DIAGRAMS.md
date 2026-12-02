# Data Flow Diagrams

Notation in Mermaid: rectangles = external entities, rounded = processes, cylinders = data stores.

## 1. Context-level DFD (Level 0)

```mermaid
flowchart LR
    AN[Analyst]
    VW[Viewer]
    AD[Administrator]
    SYS((0<br/>School Performance &<br/>Resource Allocation<br/>Analytics System))

    AN -- "CSV dataset, metadata,<br/>cleaning choices, feature &<br/>model configurations, report requests" --> SYS
    SYS -- "inspection & validation results, cleaned data,<br/>EDA charts, model metrics, predictions,<br/>risk flags, comparisons, reports" --> AN
    VW -- "view / filter requests,<br/>report requests" --> SYS
    SYS -- "dashboards, comparisons,<br/>prediction views, PDF/CSV reports" --> VW
    AD -- "user & role changes,<br/>settings" --> SYS
    SYS -- "user lists, audit log,<br/>system status" --> AD
```

*Figure 1. Context-level DFD (Level 0).*

## 2. Level 1 DFD

```mermaid
flowchart TB
    AN[Analyst]
    VW[Viewer]
    AD[Administrator]

    P1(["1.0 Manage datasets"])
    P2(["2.0 Validate data"])
    P3(["3.0 Clean data"])
    P4(["4.0 Explore data (EDA)"])
    P5(["5.0 Engineer features"])
    P6(["6.0 Train & evaluate models"])
    P7(["7.0 Predict & classify"])
    P8(["8.0 Compare schools"])
    P9(["9.0 Generate reports & dashboard"])
    P10(["10.0 Manage users & audit"])

    D1[("D1 Dataset files<br/>(Parquet versions)")]
    D2[("D2 Dataset & version metadata")]
    D3[("D3 Validation runs & issues")]
    D4[("D4 Cleaning log")]
    D5[("D5 Feature definitions & sets")]
    D6[("D6 Model registry & artefacts")]
    D7[("D7 Prediction results")]
    D8[("D8 Reports")]
    D9[("D9 Users & audit log")]

    AN -- CSV + metadata --> P1
    P1 -- raw version --> D1
    P1 -- metadata, hash --> D2
    P1 -- inspection summary --> AN

    D1 -- version data --> P2
    P2 -- issues, quality scores --> D3
    P2 -- validation report --> AN

    AN -- cleaning operations --> P3
    D3 -- issues to fix --> P3
    D1 -- version v --> P3
    P3 -- version v+1 --> D1
    P3 -- lineage --> D2
    P3 -- operation entries --> D4

    D1 -- cleaned data --> P4
    P4 -- statistics, charts --> AN
    P4 -- charts, tables --> VW

    D1 -- cleaned data --> P5
    AN -- feature selection --> P5
    P5 -- feature set --> D5

    D5 -- features --> P6
    AN -- model configuration --> P6
    P6 -- model, metrics --> D6
    P6 -- evaluation results --> AN

    D6 -- active models --> P7
    D5 -- features --> P7
    P7 -- predictions, probabilities --> D7
    P7 -- predictions, risk flags --> AN

    D1 -- indicators --> P8
    D7 -- predictions --> P8
    P8 -- comparisons --> AN
    P8 -- comparisons --> VW

    D3 & D4 & D6 & D7 -- artefacts --> P9
    P9 -- PDF/CSV --> D8
    P9 -- reports, dashboard --> VW
    P9 -- reports, dashboard --> AN

    AD -- user changes --> P10
    P10 -- users, roles --> D9
    P1 & P3 & P6 & P7 & P9 -- audit events --> D9
    D9 -- audit log --> AD
```

*Figure 2. Level 1 DFD.*

## 3. Data dictionary for flows (selected)

| Flow | Content |
|---|---|
| CSV + metadata | File bytes; name, description, source note, synthetic flag |
| Issues, quality scores | check_id, severity, column, affected_count, sample_row_ids; completeness, validity, consistency and uniqueness scores |
| Cleaning operations | operation_type, column(s), parameters (JSON), preview counts |
| Feature set | feature definition IDs and versions, computed column names, null counts |
| Model configuration | task, target, features, preprocessing, split strategy, folds, seed, hyper-parameters, threshold policy |
| Predictions, probabilities | school_id, academic_year, predicted_score or probability, predicted class, residual |
| Audit events | user_id, action, entity, entity_id, timestamp, details |
