# System Analysis Diagrams

Analysis-level diagrams (behaviour and state). Design-level diagrams (architecture, components, classes, sequences, ERD) are in [06_system_design](../06_system_design/).

## 1. Activity diagram — data preparation (validation and cleaning loop)

```mermaid
flowchart TD
    start((Start)) --> sel[Select dataset version]
    sel --> val[Run validation]
    val --> res{Errors in<br/>analysis columns?}
    res -- No --> warn{Warnings to<br/>address?}
    res -- Yes --> pick[Choose cleaning operation]
    warn -- No --> done((Ready for EDA))
    warn -- Yes --> pick
    pick --> prev[Preview affected rows]
    prev --> ok{Accept?}
    ok -- No --> pick
    ok -- Yes --> queue[Add to pending list]
    queue --> more{More operations?}
    more -- Yes --> pick
    more -- No --> commit[Commit → new version + log]
    commit --> val
```

*Figure 1. Activity diagram — data preparation (validation and cleaning loop).*

## 2. Activity diagram — modelling

```mermaid
flowchart TD
    a((Start)) --> fs[Select feature set]
    fs --> tgt{Task}
    tgt -- Regression --> lr[Target = mean_exam_score]
    tgt -- Classification --> lg[Target = underperformance_status<br/>definition fixed]
    lr --> feat[Select features<br/>leakage guard]
    lg --> feat
    feat --> split{Split strategy}
    split -- Group by school (default) --> cv[GroupKFold CV]
    split -- Temporal --> tcv[Train ≤ Y, test > Y]
    split -- Random --> w[Show leakage warning] --> cv
    cv --> fit[Fit pipeline on train folds]
    tcv --> fit
    fit --> ev[Compute metrics + baselines]
    ev --> good{Beats baseline &<br/>no unresolved warnings?}
    good -- No --> feat
    good -- Yes --> reg[Register model version]
    reg --> act[Optionally mark active]
    act --> z((End))
```

*Figure 2. Activity diagram — modelling.*

## 3. State diagram — dataset version

```mermaid
stateDiagram-v2
    [*] --> Uploaded
    Uploaded --> Validating : validate
    Validating --> Validated : success
    Validating --> ValidationFailed : engine error
    ValidationFailed --> Validating : retry
    Validated --> Superseded : cleaning committed (child version created)
    Validated --> InUse : features / models built
    InUse --> Superseded : newer version created
    Superseded --> InUse : reverted to (head moved back)
    Uploaded --> SoftDeleted : delete
    Validated --> SoftDeleted : delete
    InUse --> SoftDeleted : delete (blocked if active model depends on it)
    SoftDeleted --> [*] : purge after retention period
```

*Figure 3. State diagram — dataset version.*

## 4. State diagram — training job

```mermaid
stateDiagram-v2
    [*] --> Queued
    Queued --> Running
    Running --> Succeeded
    Running --> Failed
    Failed --> Queued : retry
    Succeeded --> Active : mark active
    Active --> Archived : another model marked active
    Succeeded --> Archived : archive
```

*Figure 4. State diagram — training job.*
