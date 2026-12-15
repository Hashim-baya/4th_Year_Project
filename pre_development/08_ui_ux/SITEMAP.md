# Sitemap and Navigation Structure

## 1. Sitemap

```mermaid
flowchart TD
    Login["/login"] --> Dash["/dashboard"]
    Dash --> DS["/datasets"]
    DS --> Up["/datasets/upload"]
    DS --> DSd["/datasets/[id]  (inspection, versions, lineage, sharing)"]
    DSd --> Val["/datasets/[id]/validation"]
    DSd --> Cl["/datasets/[id]/cleaning"]
    Dash --> EDA["/eda  (Summary · Distributions · Relationships · Groups · Geography · Disparity · Trends · Missingness)"]
    Dash --> Fe["/features"]
    Dash --> Tr["/models/train"]
    Dash --> Ev["/models  (registry) → /models/[id] (evaluation)"]
    Ev --> Cmp2["/models/compare"]
    Dash --> Pr["/predictions  → /predictions/[runId]"]
    Pr --> WI["/predictions/what-if"]
    Dash --> Co["/compare  (schools | groups)"]
    Dash --> Rp["/reports  → /reports/new"]
    Dash --> Ad["/admin/users · /admin/audit  (Administrator only)"]
    Dash --> Me["/account"]
```

*Figure 1. Sitemap.*

## 2. Primary navigation (left sidebar)

| Order | Item | Analyst | Viewer | Administrator |
|---|---|---|---|---|
| 1 | Dashboard | ✔ | ✔ | — |
| 2 | Datasets | ✔ | ✔ (shared, read-only) | ✔ (all, delete) |
| 3 | Validation | ✔ | view | — |
| 4 | Cleaning | ✔ | — | — |
| 5 | Explore (EDA) | ✔ | ✔ | — |
| 6 | Features | ✔ | — | — |
| 7 | Train | ✔ | — | — |
| 8 | Models (evaluation) | ✔ | ✔ | — |
| 9 | Predictions | ✔ | ✔ (stored runs) | — |
| 10 | Compare | ✔ | ✔ | — |
| 11 | Reports | ✔ | ✔ | — |
| 12 | Administration | — | — | ✔ |

## 3. Top bar
Logo · **dataset/version selector** (with synthetic badge) · pipeline status · job tracker · help · user menu (account, logout).

## 4. URL conventions
- The active dataset version travels as a query parameter (`?v=<versionId>`) so that views are shareable and reproducible.
- Deep links to artefacts: `/models/{id}`, `/predictions/{runId}`, `/reports/{id}`.
