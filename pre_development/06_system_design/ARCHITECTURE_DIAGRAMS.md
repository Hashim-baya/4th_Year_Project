# Architecture Diagrams

## 1. System architecture

```mermaid
flowchart TB
    User([Analyst / Viewer / Administrator])

    subgraph FE["Frontend — Next.js · React · TypeScript · Tailwind · Plotly.js"]
        Pages["Pages: Dashboard · Datasets · Validation · Cleaning · EDA ·<br/>Features · Training · Evaluation · Predictions · Compare · Reports · Admin"]
        Client["Typed API client (generated from OpenAPI)"]
        Pages --> Client
    end

    subgraph BE["Backend API — FastAPI (Python)"]
        Routers["Routers /api/v1 + Auth & RBAC dependencies + Pydantic schemas"]
        subgraph SVC["Service layer"]
            DSvc[Dataset service]
            VSvc[Validation service]
            CSvc[Cleaning service]
            ESvc[EDA service]
            FSvc[Feature engineering service]
            MSvc[ML training & evaluation service]
            PSvc[Prediction & classification service]
            CmpSvc[Comparison service]
            RSvc[Reporting service]
            USvc[User & audit service]
        end
        subgraph CORE["Analytics core (pure pandas / NumPy / scikit-learn)"]
            Schema[Schema & rules]
            Checks[Validation checks]
            Ops[Cleaning operations]
            Stats[Statistics & disparity]
            Feat[Feature definitions]
            Models[Pipelines: LinearRegression / LogisticRegression]
        end
        Jobs["Job runner (background tasks)"]
        Repo["Repositories (SQLAlchemy) & File store adapter"]
        Routers --> SVC
        SVC --> CORE
        SVC --> Jobs
        SVC --> Repo
        Jobs --> CORE
    end

    subgraph DATA["Persistence"]
        PG[("PostgreSQL<br/>metadata · lineage · logs ·<br/>models · predictions · users · audit")]
        FS[("Dataset storage<br/>Parquet versions · joblib models ·<br/>PDF reports · chart images")]
    end

    User -->|HTTPS| Pages
    Client -->|REST/JSON| Routers
    Repo --> PG
    Repo --> FS
```

*Figure 1. System architecture.*

## 2. Back-end module dependency rules

```mermaid
flowchart LR
    api[api / routers] --> services
    services --> core[analytics core]
    services --> infra[infrastructure: repositories, file store, jobs]
    infra --> db[(PostgreSQL)]
    infra --> files[(Files)]
    core -. "must not import" .-x infra
    core -. "must not import" .-x api
```

*Figure 2. Back-end module dependency rules.*

The analytics core must not import from `api` or `infrastructure` (dotted lines ending in a cross). Enforce this with an import-linter rule in CI.

## 3. Proposed back-end package layout (planning only — not created yet)

```
backend/
  app/
    api/v1/            # routers: datasets.py, validation.py, cleaning.py, eda.py, features.py,
                       #          models.py, predictions.py, compare.py, reports.py, users.py, auth.py
    schemas/           # Pydantic request/response models
    services/          # one module per domain (orchestration, permissions, persistence calls)
    core/              # analytics core: schema.py, checks/, cleaning/, stats.py, features.py, modelling.py
    infrastructure/    # db.py, models_orm.py, repositories/, filestore.py, jobs.py, pdf.py
    config.py
  tests/               # unit/, integration/, api/
```

## 4. Proposed front-end layout (planning only)

```
frontend/
  app/(auth)/login
  app/(app)/dashboard | datasets/[id] | validation | cleaning | eda | features | training | evaluation | predictions | compare | reports | admin
  components/   charts/, tables/, forms/, layout/, feedback/
  lib/          api-client (generated), auth, formatters
```
