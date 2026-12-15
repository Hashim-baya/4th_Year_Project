# Feasibility Study

Overall verdict: **feasible**, with the conditions listed in §6.

## 1. Technical feasibility

| Technology | Role | Suitability | Risk / mitigation |
|---|---|---|---|
| **Python 3.12+** | Back end and analytics language | Industry standard for data science; one language for the API and ML | Version drift → pin with `pyproject.toml` / a lock file |
| **pandas** | Tabular loading, validation, cleaning, aggregation | Handles 100k × 61 rows in memory in seconds. Verified: the generator and validator process the 100k dataset in about 15 s and 25 s respectively on the development laptop. | Memory for very large uploads → enforce a file-size limit; optional chunked profiling |
| **NumPy** | Vectorised numerics | Underpins pandas and scikit-learn | — |
| **scikit-learn** | Linear and Logistic Regression, pipelines, CV (`GroupKFold`, `TimeSeriesSplit`), metrics | Mature, well documented (Pedregosa et al., 2011); `Pipeline` prevents preprocessing leakage | Model persistence → `joblib` plus a version check |
| **statsmodels** (recommended addition) | Coefficient standard errors, CIs, p-values, VIF, diagnostics | scikit-learn does not report inferential statistics, which RQ2 needs | Extra dependency (lightweight) |
| **Matplotlib / Seaborn** | Static charts for PDF reports and notebooks | Publication-quality output | — |
| **Plotly** | Interactive charts (front end via Plotly.js / react-plotly) | Zoom and hover suit EDA | Bundle size → dynamic import |
| **FastAPI** | REST API | Async, typed (Pydantic) validation, automatic OpenAPI docs | Long-running training → background tasks / job table |
| **Next.js + React + TypeScript** | Web UI | Component model, routing, type safety | Learning curve → use a component library (e.g., shadcn/ui) |
| **Tailwind CSS** | Styling | Fast, consistent UI | — |
| **PostgreSQL** | Metadata, logs, model registry, predictions | ACID, JSONB for flexible metrics, strong constraints | Hosting limits → free-tier managed PostgreSQL or local Docker |
| **Jupyter Notebook** | Research prototyping, EDA experiments | Ideal for Phase C before productionising | Notebook-to-code drift → port code into tested modules |
| **Git / GitHub** | Version control, issues, CI | Standard | Large CSVs (≈ 40 MB each) are within GitHub's 100 MB file limit. Consider Git LFS or regenerating from the seed. |

**Dataset-scale check (measured).** Generating 100,000 reference rows plus 101,000 raw rows took 14.6 s. Full validation, including 5-fold group cross-validation of both models, took about 24 s. Interactive performance targets in the SRS are therefore realistic.

**Conclusion:** technically feasible.

## 2. Operational feasibility

| Aspect | Assessment |
|---|---|
| Intended users | Analysts or planners with spreadsheet-level data skills; viewers who read dashboards |
| Usability | A guided, stepper-style workflow; defaults that are safe (for example, group-aware splitting); contextual help |
| Accessibility | WCAG 2.1 AA targets (keyboard navigation, contrast, chart alternatives as tables) |
| Training | A user manual, an in-app glossary and a demo dataset. About 2 hours of onboarding is expected for analysts. |
| Operational requirements | A modern browser; a server with about 2 GB RAM; PostgreSQL; file storage for datasets and models |
| Expected workflow | Upload → validate → clean → EDA → features → train → evaluate → predict/classify → compare → report |
| Challenges | Users may over-trust model outputs (mitigated by limitation banners and probability displays); schemas of real datasets may differ (column mapping is a "Should" requirement); lack of access to real users for testing (use proxies and record this as a limitation) |

**Conclusion:** operationally feasible, subject to usability testing.

## 3. Economic feasibility

All figures are **estimates** (December 2026; KES; prices change and must be re-checked before purchase). Exchange rate assumption: 1 USD ≈ KES 130 (estimate).

| Item | Option | One-off (KES) | Recurring (KES) | Notes |
|---|---|---|---|---|
| Development hardware | Existing laptop | 0 | — | Assumed available |
| Software | Python, Node.js, VS Code, PostgreSQL, Git | 0 | 0 | Open source / free |
| Front-end hosting | Vercel Hobby or Netlify free tier | 0 | 0 | Free-tier limits apply (estimate) |
| Back-end hosting | Render / Railway / Fly.io free or entry tier | 0 | 0–1,000 per month | Free tiers may sleep; an entry tier is roughly USD 5–7 per month (estimate) |
| Database | Neon / Supabase free tier, or PostgreSQL on the same VM | 0 | 0 | Storage limits ~0.5–1 GB (estimate) |
| File storage | Local disk on the API host, or S3-compatible free tier | 0 | 0 | |
| Domain (optional) | `.com` or `.co.ke` | — | ≈ 1,500–2,500 per year | Optional; a subdomain from the hosting platform is free |
| Internet | Data bundles / Wi-Fi | — | ≈ 1,000–3,000 per month | Student's existing connection |
| Maintenance | Developer time | — | Opportunity cost | Academic project, so not costed |
| Printing / binding of report | | ≈ 1,500–3,000 | — | University-dependent |
| **Total (minimum)** | Free tiers, no domain | **≈ 1,500–3,000** | **≈ 1,000–3,000 per month** (internet) | |
| **Total (comfortable)** | Paid back-end tier and domain | **≈ 3,000** | **≈ 2,000–4,000 per month** | |

**Conclusion:** economically feasible on a student budget.

## 4. Schedule feasibility

An estimated **32 weeks** of part-time effort (about 15–20 h per week), including about 3 weeks of buffer. See [PROJECT_TIMELINE.md](PROJECT_TIMELINE.md). The critical path runs through requirements → dataset → DS research → back end → integration → testing → report. The biggest schedule risk is front-end and back-end integration, mitigated by building vertical slices early (upload + validation end-to-end by Week 14).

**Conclusion:** feasible if the "Could" requirements are deferred when the schedule slips.

## 5. Data feasibility

| Aspect | Assessment |
|---|---|
| Availability of real data | Real school-level microdata (enrollment, staffing, facilities, finance, results) for Kenya is **not assumed to be openly available** at the needed granularity. Aggregate statistics may appear in official publications **[requires verification]**. Access to microdata would require formal requests and approvals. |
| Potential sources | Ministry of Education statistical publications; KNBS; county education offices; the UNESCO UIS database (national aggregates); open data portals. Each must be checked for licence and granularity. |
| Completeness, quality and consistency | Administrative data commonly has missing values, inconsistent labels and duplicates. The synthetic raw file reproduces these so that the tooling is ready for them. |
| Access restrictions and privacy | School-level aggregates are lower risk than learner data, but school identities, and small-group counts such as special-needs numbers, can still be sensitive. Real data requires a data-sharing agreement and ethics approval. |
| Suitability for regression and classification | Checked on the synthetic data with preliminary verification models: Linear Regression R² ≈ 0.64 (GroupKFold) and Logistic Regression ROC-AUC ≈ 0.89, both well above baselines, with no feature acting as a target proxy (max \|r\| = 0.66). These are preliminary synthetic-data results that confirm the data is learnable; they are not research findings. See [validation_report.md](../../dataset/validation/validation_report.md). |
| **Challenges of synthetic data** | (1) Relationships are built in by design, so "findings" restate the generator's assumptions and are **not evidence about real schools**. (2) Distributions and effect sizes may not match reality. (3) Real data can have messier, unanticipated issues. (4) Risk of misrepresentation, mitigated by the provenance column, declarations and naming. (5) Examiners may question external validity, so this is stated as a limitation and the pipeline is designed to accept real data unchanged. |

**Conclusion:** feasible for development and demonstration. Empirical claims require real data.

## 6. Conditions for proceeding

| # | Condition | Status (2026-12-03) |
|---|---|---|
| 1 | Supervisor approval of the scope, the SRS and the use of synthetic data | **Met.** Approval of the scope, objectives, requirements, synthetic-dataset approach and underperformance definition recorded |
| 2 | Literature references verified | **Met for bibliographic details and claims (abstract level).** Full-text reading continues in Phase A ([REFERENCES.md](../../docs/REFERENCES.md)) |
| 3 | If real data is pursued, an ethics and data-access decision is obtained before Phase C ends | Open. Not required while the approved synthetic dataset is used |

## References

- Pedregosa, F., Varoquaux, G., Gramfort, A., Michel, V., Thirion, B., Grisel, O., Blondel, M., Prettenhofer, P., Weiss, R., Dubourg, V., Vanderplas, J., Passos, A., Cournapeau, D., Brucher, M., Perrot, M., & Duchesnay, É. (2011). Scikit-learn: Machine learning in Python. *Journal of Machine Learning Research, 12*, 2825–2830.
- W3C. (2018). *Web Content Accessibility Guidelines (WCAG) 2.1* (W3C Recommendation, 5 June 2018). https://www.w3.org/TR/WCAG21/

> Verified on 2026-12-03. See [REFERENCES.md](../../docs/REFERENCES.md).
