# School-Level Performance and Resource Allocation Analytics System

*Final-year Computer Science project (4th year): Software Engineering + Data Science · aligned with SDG 4 (Quality Education)*

A planned web-based **decision-support** platform for analysing school-level educational data. It will:

- validate and clean school datasets with a full audit trail;
- explore resource disparities;
- predict mean examination performance with **Linear Regression**;
- flag schools at risk of underperformance with **Logistic Regression**, for human review;
- compare schools and generate reports.

The system supports, and never automates, resource-allocation decisions.

> **Current stage: Phase C (data science experimentation) implemented on branch `phase-c/data-science`; ready for academic review subject to identified corrections.** Notebooks 01–06 cover cleaning, exploration, feature engineering, linear regression and logistic regression on the synthetic dataset. Several items are pending, including reviewer approval of the `cleaned_v2` funding corrections; the classifier is not approved for unsupervised or equitable screening. **No application code (front end, back end, API, database migrations) has been written yet.** See the [Phase C status and remaining work](docs/phase_c/PHASE_C_STATUS_AND_REMAINING_WORK.md) and the earlier [readiness report](pre_development/13_readiness/PRE_DEVELOPMENT_READINESS_REPORT.md).

## Synthetic data notice

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**
> The dataset uses real Kenyan county names for geographic context, but every school name, sub-county label and numeric value is generated. It is not Kenyan government, ministry, county, school or examination data.

## Repository map

```text
├── README.md
├── pre_development/            SDLC phases 1–14 (initiation → readiness)
│   ├── 01_project_initiation/  PID, problem analysis, justification, stakeholders
│   ├── 02_research/            RQs & objectives, literature framework & search, gap, conceptual framework
│   ├── 03_feasibility/         feasibility study, timeline
│   ├── 04_requirements/        SRS, RTM, use cases
│   ├── 05_system_analysis/     analysis, workflow, diagrams
│   ├── 06_system_design/       architecture, DFDs, UML, database, API
│   ├── 07_data_science/        methodology, ML data prep, features, modelling, evaluation
│   ├── 08_ui_ux/               UI/UX spec, sitemap, wireframes
│   ├── 09_security/            security, privacy & ethics
│   ├── 10_testing/             test & QA plan
│   ├── 11_project_management/  implementation plan, risks, milestones, dev environment
│   ├── 12_academic_documentation/ final report structure
│   └── 13_readiness/           readiness, audit and completion reports
├── dataset/
│   ├── raw/                    working dataset with intentional quality issues (101,000 × 61)
│   ├── reference/              clean ground truth (100,000 × 61) + injection log — verification only
│   ├── schema/                 dataset_schema.json
│   ├── scripts/                generate_dataset.py, validate_dataset.py, verify_dataset_integrity.py, schema_definition.py
│   ├── documentation/          data dictionary, generation/quality reports, preview, usage guide
│   └── validation/             validation and integrity reports, JSON results
└── docs/                       documentation index, glossary, checklist, references
```

Full index: [docs/DOCUMENTATION_INDEX.md](docs/DOCUMENTATION_INDEX.md).

## Dataset at a glance

| Property | Value |
|---|---|
| Granularity | One school in one academic year (2015–2024); key `school_id` + `academic_year` |
| Size | 100,000 clean records from 11,081 schools; the raw file has 101,000 rows (with duplicates) |
| Columns | 61: identification, geography, enrollment, teachers, infrastructure, textbooks, finance, derived indicators, exam score, underperformance label |
| Quality issues | 114,740 injected and logged issues across 32 types (missing values, duplicates, format, categorical, logical, outliers, …) |
| Verified | Reference dataset passes 43/43 validation checks; generation is byte-reproducible with seed 20251203 |
| Learnability (GroupKFold) | Linear Regression R² ≈ 0.64; Logistic Regression ROC-AUC ≈ 0.89. Preliminary synthetic-data verification results, not research findings |
| Integrity | Raw, reference and injection log mutually consistent (31/31 checks); every injected change is logged |

### Regenerate and validate

```bash
pip install numpy pandas scikit-learn          # scikit-learn only needed for validation's model checks
python dataset/scripts/generate_dataset.py     # ≈ 15 s; writes raw, reference, log, schema, dictionary
python dataset/scripts/validate_dataset.py --write-preview dataset/documentation/DATASET_PREVIEW.md
python dataset/scripts/verify_dataset_integrity.py   # cross-checks raw vs reference vs injection log
```

Options: `--n-records 50000..150000`, `--seed`, `--output-dir`. Run `--help` for details.

### Dataset version control

The CSV files are tracked with normal Git: raw and reference are about 38 MB each, and the injection log is 6.5 MB, all below GitHub's 50 MB warning and 100 MB limit. The files were written on Windows and use CRLF line endings. `.gitattributes` marks `*.csv` as `-text`, so Git stores and checks them out byte-for-byte on every platform. If a larger dataset is generated (for example, 150,000 rows is about 57 MB per file), either track `*.csv` with Git LFS (`git lfs track "dataset/**/*.csv"`) or omit the CSVs and regenerate them from the committed script and seed. Regeneration on Windows reproduces the files byte-for-byte. On Linux or macOS the content is identical but the line endings are LF, so compare the LF-normalised SHA-256 hashes in [dataset_integrity_report.md](dataset/validation/dataset_integrity_report.md) rather than raw byte hashes.

## Planned technology stack

Next.js · React · TypeScript · Tailwind CSS · Plotly | FastAPI · Python | pandas · NumPy · scikit-learn · statsmodels · Matplotlib/Seaborn | PostgreSQL | Jupyter · Git · GitHub
