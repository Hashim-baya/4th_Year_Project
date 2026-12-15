# Development Environment Plan

This plan documents the environment to set up in Phase D. **Nothing here has been installed or created yet**, apart from what the dataset scripts already use. §1a records the environment verified for Phase C (Data Science experimentation).

## 1. Runtime versions

| Tool | Recommendation | Notes |
|---|---|---|
| Python (application) | **3.12.x** (or 3.13.x) | The broadest wheel support for scientific packages. The development machine currently has Python 3.15.2, which runs the dataset scripts. Use a dedicated 3.12 or 3.13 virtual environment for the application to avoid lagging package support. |
| Node.js | **22 LTS** (or the current Active LTS at the start of Phase F) | Required by Next.js |
| PostgreSQL | **16** (≥ 15) | Locally through Docker; managed in deployment |
| Git | ≥ 2.40 | — |
| Docker Desktop | Optional but recommended | PostgreSQL locally; Compose fallback deployment |

## 1a. Verified environment for Phase C (2026-12-03)

| Item | Found on the development machine |
|---|---|
| Python | 3.15.2 (default). The Python launcher also lists 3.12, but it **fails to start** ("not a valid Win32 application"); repair or reinstall it before Phase D |
| Data science packages (3.15.2) | numpy 2.5.5, pandas 3.1.1, scikit-learn 1.9.1, scipy 1.18.1, statsmodels 0.15.0, matplotlib 3.11.2, seaborn 0.13.2 |
| Notebooks | JupyterLab 4.6.6, Notebook 7.6.5, ipykernel 7.4.0 |
| Not installed | `pyarrow` (needed only to save cleaned versions as Parquet; CSV can be used instead) and `plotly` (only for interactive charts) |

**Conclusion:** Phase C can start on the existing Python 3.15.2 installation. For reproducibility, create a project virtual environment (`python -m venv .venv`) and record `pip freeze` in the notebooks' first cell. Install `pyarrow` only if Parquet output is wanted.

## 2. Tools
- **Git + GitHub:** repository, Issues and Projects (backlog), Actions (CI).
- **VS Code** extensions: Python, Pylance, Ruff, Jupyter, ESLint, Prettier, Tailwind CSS IntelliSense, Mermaid preview, Docker, GitLens.
- **Jupyter:** JupyterLab or VS Code notebooks for Phase C, inside the same virtual environment.
- **Reference manager:** Zotero (APA 7 style).

## 3. Python virtual environment

```bash
# Windows (PowerShell), using the Python launcher
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -e "backend[dev]"         # once backend/pyproject.toml exists
```

Use `pyproject.toml` with pinned versions and a lock file (`uv lock` or `pip-tools`). Keep separate dependency groups for runtime and development.

**Planned Python dependencies**

| Group | Packages |
|---|---|
| Runtime | fastapi, uvicorn[standard], pydantic, pydantic-settings, sqlalchemy (2.x), psycopg[binary], alembic, pandas, numpy, pyarrow, scikit-learn, statsmodels, joblib, matplotlib, seaborn, plotly, jinja2, weasyprint (or reportlab), argon2-cffi, pyjwt, python-multipart |
| Development | pytest, pytest-cov, hypothesis, httpx, testcontainers, schemathesis, ruff, black, mypy, import-linter, pip-audit, pre-commit, jupyterlab |

## 4. Front-end dependencies (planned)
next, react, react-dom, typescript, tailwindcss, plotly.js-dist-min + react-plotly.js (dynamic import), @tanstack/react-query, @tanstack/react-table, zod, react-hook-form, an accessible component library (shadcn/ui on Radix), and openapi-typescript (client generation). Development: eslint, prettier, vitest, @testing-library/react, msw, @playwright/test, @axe-core/playwright.

## 5. Database environment

```bash
docker run --name spraas-db -e POSTGRES_USER=spraas -e POSTGRES_PASSWORD=<dev-only> \
  -e POSTGRES_DB=spraas -p 5432:5432 -d postgres:16
```

Use separate databases for `dev` and `test`. CI uses a PostgreSQL service container.

## 6. Environment variables (names only; values never committed)

| Variable | Purpose |
|---|---|
| `DATABASE_URL` | PostgreSQL connection string |
| `FILE_STORAGE_PATH` / `S3_*` | Dataset, model and report storage |
| `JWT_SECRET`, `JWT_ACCESS_TTL_MIN`, `JWT_REFRESH_TTL_DAYS` | Auth |
| `CORS_ORIGINS` | Allowed front-end origin(s) |
| `MAX_UPLOAD_MB` (50), `MAX_ROWS` (150000) | Upload limits |
| `SOFT_DELETE_RETENTION_DAYS` (30) | Retention |
| `NEXT_PUBLIC_API_BASE_URL` | Front-end API base |

Provide a `.env.example`; add `.env` to `.gitignore`.

## 7. Development conventions
- **Python:** Ruff (lint + isort), Black (line length 100), mypy (strict for `core/`), type hints, Google-style docstrings.
- **TypeScript:** strict mode, ESLint (Next.js config), Prettier.
- **Commits:** Conventional Commits (`feat(cleaning): add category mapping op`), referencing FR IDs where relevant (`Refs FR-DC-04`).
- **Tests next to features**, with the naming `test_<module>_<behaviour>`.
- **Pre-commit hooks:** ruff, black, prettier, end-of-file fixer, and a large-file check (allow the dataset CSVs explicitly or use Git LFS).

## 8. Branching strategy
- `main`: always deployable; protected (PR + green CI).
- `develop` is optional. For one developer, short-lived **feature branches** off `main` (`feature/FR-DV-validation-engine`, `fix/…`, `docs/…`) merged by PR are simpler.
- Tags for milestones (`m3-vertical-slice`, `v1.0-defence`).

## 9. Documentation conventions
- Markdown in `docs/` and `pre_development/`; Mermaid for diagrams; ADRs (Architecture Decision Records) in `docs/adr/NNN-title.md` for significant decisions (e.g., Parquet vs DB rows).
- Keep the RTM and the readiness checklist updated per milestone.
- The API is documented through OpenAPI (auto-generated) plus the design specification.
- Synthetic-data declarations are preserved in all derived artefacts.

## 10. Repository layout (target)

```
/
├── README.md
├── pre_development/        # this package (SDLC phases 1–14)
├── dataset/                # synthetic data, schema, scripts, documentation, validation
├── docs/                   # index, glossary, checklist, ADRs, user manual (later)
├── notebooks/              # Phase C research: 01_data_understanding.ipynb … 08_interpretation_and_reporting.ipynb
├── backend/                # FastAPI app (Phase D — not created yet)
└── frontend/               # Next.js app (Phase F — not created yet)
```
