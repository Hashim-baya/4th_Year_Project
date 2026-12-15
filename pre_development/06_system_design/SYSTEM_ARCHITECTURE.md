# System Architecture

## 1. Architectural style — recommendation

| Option | Pros | Cons | Verdict |
|---|---|---|---|
| Monolith (single Next.js app with API routes and Python via subprocess) | Simple deployment | Mixes languages awkwardly; poor fit for pandas and scikit-learn | ✗ |
| Microservices (separate services per module) | Independent scaling | Excessive operational complexity for one developer | ✗ |
| **Modular monolith back end + separate SPA/SSR front end (client–server, layered)** | Clear boundaries, one Python deployable, simple operations, modules can be extracted later | Requires module discipline | **✔ Recommended** |

The back end is a **layered modular monolith**:

```
API layer (FastAPI routers, Pydantic schemas, auth dependencies)
   ↓
Service layer (one module per domain: datasets, validation, cleaning, eda, features, modelling, prediction, comparison, reporting, users)
   ↓
Analytics core (pure Python/pandas/scikit-learn functions; no web or DB code → unit-testable)
   ↓
Infrastructure layer (repositories for PostgreSQL via SQLAlchemy; file store for Parquet/joblib/PDF; job runner)
```

**Key principle.** The analytics core is framework-independent. The same functions run in Jupyter during research (Phase C) and in the API. This avoids notebook-to-production drift.

## 2. Technology responsibilities

| Layer | Technology | Responsibility |
|---|---|---|
| Front end | **Next.js** (App Router) | Routing, page layouts, server-side rendering of shells, auth session handling |
| | **React** | Component model for the workflow pages |
| | **TypeScript** | Type-safe API client generated from the OpenAPI spec |
| | **Tailwind CSS** | Styling and design tokens; accessible contrast |
| | **Plotly.js** (react-plotly) | Interactive charts (histograms, box, scatter, heatmap, ROC/PR) |
| Back end | **FastAPI** | REST endpoints, request validation (Pydantic), OpenAPI docs, dependency-injected auth |
| | **Python 3.12+** | Service and analytics code |
| | Background jobs | FastAPI `BackgroundTasks` initially, with a `jobs` table for status; upgrade path to RQ or Celery if needed |
| Data science | **pandas / NumPy** | Loading, validation, cleaning, aggregation, feature computation |
| | **scikit-learn** | Pipelines, Linear and Logistic Regression, GroupKFold, metrics |
| | **statsmodels** (recommended) | Coefficient CIs, p-values, VIF |
| | **Matplotlib / Seaborn** | Static figures embedded in PDF reports |
| | **Plotly (Python)** | Optional server-side figure JSON for the front end |
| Reporting | **WeasyPrint** or **ReportLab** (decide at Phase D) | HTML/Jinja2 → PDF rendering |
| Database | **PostgreSQL** | Metadata, lineage, logs, model registry, prediction results, users, audit |
| File storage | Local volume (development) / S3-compatible (deployment) | Dataset versions (Parquet), model artefacts (joblib), reports (PDF), charts |
| Research | **Jupyter** | Prototyping EDA and models before porting into the analytics core |
| Engineering | **Git / GitHub** (+ GitHub Actions) | Version control, CI (lint, tests, type checks) |

## 3. Data storage strategy

- **Dataset contents** are stored as **Parquet files** (one per version), not as rows in PostgreSQL. Parquet is columnar and compressed (fast to load 100k × 61), and it preserves dtypes. The schema can vary between uploads without migrations. Immutability is enforced by content hash.
- **PostgreSQL** stores everything that needs relational integrity and querying: datasets, versions and lineage, validation issues, cleaning logs, feature definitions, models and metrics (JSONB), prediction results, reports, users and audit.
- **Prediction results** are stored relationally (`prediction_results`), so dashboards and comparisons can query them efficiently.

## 4. Cross-cutting concerns

| Concern | Approach |
|---|---|
| Authentication | Email and password; Argon2id hashing; short-lived JWT access token in an httpOnly cookie plus a refresh token |
| Authorisation | Role checks plus dataset ownership and sharing checks in FastAPI dependencies |
| Validation | Pydantic for API payloads; the schema-driven validator for datasets |
| Errors | Uniform error envelope `{error: {code, message, details}}`; problem-specific codes |
| Logging | Structured JSON logs; a separate `audit_logs` table for business events |
| Configuration | Environment variables (12-factor); `.env` for development only |
| Reproducibility | Seeds, library versions and dataset hashes stored with every model and report |
| Performance | Cached profiles per version; vectorised operations; pagination; aggregated data sent to charts (not raw 100k rows) |

## 5. Deployment view (target)

```mermaid
flowchart LR
    B[Browser] -- HTTPS --> FE[Next.js app<br/>Vercel / Node host]
    FE -- HTTPS REST /api/v1 --> BE[FastAPI app<br/>Uvicorn/Gunicorn<br/>Render / Railway / VM]
    BE --> PG[(PostgreSQL<br/>managed or container)]
    BE --> FS[(File storage<br/>volume / S3-compatible)]
```

*Figure 1. Deployment view (target).*

For the defence, a **Docker Compose** local deployment (front end, back end, PostgreSQL) is the fallback when free-tier hosting is unreliable.

Diagrams: [ARCHITECTURE_DIAGRAMS.md](ARCHITECTURE_DIAGRAMS.md), [DATA_FLOW_DIAGRAMS.md](DATA_FLOW_DIAGRAMS.md), [UML_DIAGRAMS.md](UML_DIAGRAMS.md).
