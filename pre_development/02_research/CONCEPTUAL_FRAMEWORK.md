# Conceptual Framework

## 1. Framework diagram

```mermaid
flowchart LR
    subgraph IV["Independent variables: school resources"]
        T["Teaching resources<br/>• pupil-teacher ratio<br/>• trained-teacher ratio<br/>• teacher availability<br/>• experience"]
        L["Learning materials<br/>• textbook-to-pupil ratio<br/>• materials adequacy"]
        I["Infrastructure<br/>• classrooms & condition<br/>• electricity, water, sanitation<br/>• library, labs, ICT<br/>→ infrastructure score"]
        F["Finance<br/>• funding per pupil<br/>• budget allocation shares"]
    end
    subgraph CV["Contextual / control variables"]
        G["Geography<br/>county, region,<br/>urban/rural, remoteness"]
        S["School characteristics<br/>level, ownership, type,<br/>enrollment size"]
        P["Prior performance<br/>(previous-year score)<br/>— forecasting scenario only"]
    end
    subgraph MOD["Analytical process: data pipeline"]
        Q["Data quality<br/>validation & cleaning"]
        FE["Feature engineering<br/>ratios, composites,<br/>encodings"]
    end
    subgraph DV["Dependent variables"]
        Y["Mean examination score<br/>(continuous)"]
        U["Underperformance status<br/>(bottom quartile of<br/>year × level cohort)"]
    end
    subgraph M["Analytical models"]
        LR["Linear Regression<br/>→ predicted score"]
        LG["Logistic Regression<br/>→ risk probability & class"]
    end
    subgraph O["Decision-support outputs"]
        D["Disparity summaries · school comparison ·<br/>risk lists · reports — for HUMAN review"]
    end
    UNOBS(["Unobserved factors<br/>leadership, intake, community<br/>(not in data)"])

    T & L & I & F --> Q
    G & S & P --> Q
    Q --> FE
    FE --> LR & LG
    Y -. "trains" .-> LR
    U -. "trains" .-> LG
    LR --> D
    LG --> D
    FE --> D
    UNOBS -. "influence" .-> Y
    G -. "associated with" .-> T & I & F
    Y -->|"cohort 25th percentile rule"| U
```

*Figure 1. Conceptual framework: school resources (independent variables), context (control variables), the analytical process, the models, the dependent variables and the decision-support outputs.*

## 2. Explanation

**Independent variables.** Four resource domains are hypothesised to be associated with academic performance:

- **Teaching resources:** teacher supply (pupil–teacher ratio), qualification (trained-teacher ratio), presence (availability) and experience.
- **Learning materials:** core textbook availability per pupil.
- **Infrastructure:** physical capacity and condition, and basic services. The services cover five of the seven SDG 4.a.1 service types (electricity, internet, computers, drinking water, sanitation), summarised in a documented composite score. The dataset has no handwashing or disability-adaptation variables, so it cannot represent indicator 4.a.1 completely.
- **Finance:** funding per pupil and how budgets are allocated.

**Contextual variables.** Geography and school characteristics are associated with *both* resources and performance, so they act as potential confounders (control variables). Including them as controls avoids attributing location or ownership differences to individual resources. Prior performance is included **only** in the forecasting scenario (predicting next year for known schools), because it captures persistent unobserved school factors.

**Data quality and feature engineering (analytical process).** These are processing stages, not variables. They are deliberately *not* called moderators, which in statistics are variables that change the strength of a relationship. The reliability of every downstream estimate depends on how data errors are handled (RQ5) and on how features are constructed. Feature construction must use only information available at prediction time.

**Dependent variables.**

- The *mean examination score* is the regression target.
- *Underperformance status* is a binary label: 1 if the score is below the 25th percentile of the school's academic-year × education-level cohort. It is defined before modelling and is used only as the classification target. It is never an input.

**Unobserved factors.** Leadership quality, learner intake and community characteristics influence scores but are not in the data. This limits explanatory power and is why outputs are **associational**. The synthetic generator includes such an unobserved factor deliberately, so that this limitation is visible in model results.

**Outputs.** Model predictions, risk probabilities and disparity analyses feed **decision-support outputs for human review**. They are not automated allocations.

## 3. Variable operationalisation

| Construct | Indicator(s) in dataset | Formula / source |
|---|---|---|
| Teacher supply | `pupil_teacher_ratio` | enrollment / teachers |
| Teacher qualification | `trained_teacher_ratio` | trained / total teachers |
| Teacher presence | `teacher_availability` | % of teaching days present |
| Learning materials | `textbook_to_pupil_ratio` | core books / (3 × enrollment) |
| Crowding | `pupils_per_classroom` | enrollment / classrooms |
| Infrastructure | `infrastructure_score` | weighted composite (0–100) |
| Finance | `funding_per_pupil` | budget / enrollment |
| Overall resources | `resource_availability_score` | composite (0–100) |
| Performance | `mean_exam_score` | synthetic 0–100 |
| Risk | `underperformance_status` | cohort 25th-percentile rule |

Full definitions: [DATA_DICTIONARY.md](../../dataset/documentation/DATA_DICTIONARY.md).
