# Pre-Development Completion Report

**Project:** School-Level Performance and Resource Allocation Analytics System
**Phase:** Pre-development (SDLC phases 1–14) · **Date:** 2026-12-03
**Scope note:** No application code (front end, back end, API, migrations, ML application pipeline) has been written. Only documentation, a dataset and the dataset generation and validation scripts were produced.

## 1. Project overview
A web-based decision-support system for school-level educational data. It validates and cleans datasets, analyses resource disparities, predicts mean examination scores with Linear Regression, and flags schools at risk of underperformance with Logistic Regression **for human review**. It is aligned with SDG 4 (targets 4.1, 4.5, 4.a, 4.c). Planned stack: Next.js/React/TypeScript/Tailwind/Plotly, FastAPI/Python, pandas/NumPy/scikit-learn, PostgreSQL.

## 2. Work completed
| SDLC phase | Outcome |
|---|---|
| 1 Initiation | PID, problem analysis (claims classified by evidence status), justification, stakeholder analysis |
| 2 Research | Title evaluation, 6 research questions, 1 general + 6 specific objectives, a 22-theme literature framework, search strategy and verification register, gap analysis, conceptual framework |
| 3 Feasibility | Technical (measured), operational, economic (labelled estimates), schedule (32 weeks), data feasibility |
| 4 Requirements | SRS: 111 functional requirements (75 Must / 31 Should / 5 Could) across 12 modules; 23 measurable NFRs; RTM; 13 use cases |
| 5 System analysis | As-is and to-be analysis, 3 roles, business rules, workflow with iteration paths, activity and state diagrams |
| 6 System design | Modular-monolith architecture, architecture and component diagrams, context and Level 1 DFDs, UML (use case, activity, 3 sequence, component, class), 17-table 3NF database design, 70-endpoint API specification |
| 7 Dataset | Generator, validator, schema, data dictionary, raw, reference and injection-log files, generation, quality, preview and usage documentation |
| 8 Data science | Methodology, ML data preparation (group and temporal splitting, leakage rules), feature engineering, modelling, evaluation plans |
| 9 UI/UX | 13 page specifications (empty, error and loading states, accessibility), sitemap, 7 wireframes |
| 10 Security and ethics | Upload hardening, RBAC + object-level authorisation, PII screening, retention, audit, responsible-ML and human-oversight controls |
| 11 Testing | Test strategy across 15 levels, 85 sample test cases traced to requirements |
| 12 Project management | Implementation plan (phases A–J), 17-item risk register, milestones M0–M9, development environment plan |
| 13 Academic | Proposed final report structure (to be adapted to university guidelines) |
| 14 Readiness | Readiness report with a COMPLETE / NEEDS REVIEW / INCOMPLETE / BLOCKING checklist |

## 3. Documents generated
- **pre_development/** (40 documents): 4 initiation, 5 research, 2 feasibility, 3 requirements, 3 analysis, 6 design, 5 data science, 3 UI/UX, 1 security, 1 testing, 4 project management, 1 academic, 2 readiness (including this report).
- **dataset/documentation/** (5): data dictionary, generation report, quality report, preview, usage guide.
- **docs/** (3): documentation index, glossary, checklist. Root README.
- Full index: [DOCUMENTATION_INDEX.md](../../docs/DOCUMENTATION_INDEX.md).

## 4. Dataset generation status
**Generated and verified.** `generate_dataset.py` (seed 20251203) ran successfully in about 15 s. A second run produced byte-identical raw, reference and log files. Generation was also tested at 50,000 and 150,000 records.

## 5. Dataset size
| File | Rows × columns | Size |
|---|---|---|
| Reference (clean ground truth) | **100,000 × 61** (11,081 schools, 2015–2024) | 38 MB |
| Raw (working file with quality issues) | **101,000 × 61** (+ 800 exact and 200 conflicting duplicates) | 38 MB |
| Injection log | 114,740 entries | 6.5 MB |

Granularity: one school in one academic year; key `school_id` + `academic_year`. Every row is marked `record_provenance = SYNTHETIC`.

## 6. Dataset validation results
- **Reference:** 43 / 43 checks PASS (schema, types, ranges, categories, identifiers, 17 logical rules, 10 derived formulas, panel, lag and label consistency).
- **Raw:** problems detected in 33 checks, as intended. Detections were cross-checked against the injection log (for example, sub-county mismatch 291 detected vs 300 injected; good classrooms > total 299 vs 300).
- **Modelling suitability (GroupKFold by school):** Linear Regression R² 0.641, MAE 5.60 (mean baseline R² ≈ 0); Logistic Regression ROC-AUC 0.893, recall 0.81, F1 0.68 (majority accuracy 0.75). Temporal forecast with the lagged score: R² 0.721. The largest feature–target correlation is 0.66, so no feature is a proxy for the target. Target: 24.98% underperforming (cohort bottom quartile).
- Full report: [validation_report.md](../../dataset/validation/validation_report.md).

## 7. Dataset quality issues (raw file)
32 issue types: missing values (MCAR, MAR budget, missing target; 0.92% of cells overall, at most 5% per column), categorical and spelling variants (47,488 non-canonical values), binary representations, numeric format problems (thousands separators, "KES", "%", text tokens), sentinels, negative or impossible values, outliers (×10, ×1000, ÷1000, ×20), logical inconsistencies (sums, part > whole, flag and dependency conflicts, geography), stale derived values, identifier and year formats, and duplicates. Details: [DATASET_QUALITY_REPORT.md](../../dataset/documentation/DATASET_QUALITY_REPORT.md).

## 8. Research preparation status
The framework, search strategy, gap analysis and conceptual framework are complete. **Outstanding:** 29 seed references must be checked against their original sources; the literature review chapter is not yet written; candidate gaps C1–C5 await the search.

## 9. Requirements documentation status
SRS, RTM and use cases are complete and internally consistent (requirement and test IDs cross-checked by script). **Awaiting supervisor sign-off.**

## 10. System design preparation status
Complete: architecture, DFDs, UML, database and API. **Outstanding:** a render check of the Mermaid and PlantUML diagrams; the choice of PDF library (Phase D spike).

## 11. Data science methodology status
Complete. Key decisions: group-aware evaluation by default; a separate temporal forecasting scenario; target-derived and identifier columns blocked; a recall-oriented threshold policy chosen on validation folds; subgroup (fairness) analysis. **For confirmation:** the cohort bottom-quartile definition of underperformance.

## 12. Security and ethical planning status
Complete as a plan. **Outstanding:** confirm the university ethics procedure before any usability testing with participants.

## 13. Testing planning status
Complete as a plan (85 sample cases with placeholders for actual results). No application tests are implemented, as required.

## 14. Project management status
Complete. **Outstanding:** map the relative week plan onto the real academic calendar.

## 15. Readiness assessment
**Not yet ready. Conditionally ready, pending one blocking item:** supervisor approval of the scope, requirements, synthetic-data strategy and underperformance definition. No technical blockers were found. See [PRE_DEVELOPMENT_READINESS_REPORT.md](PRE_DEVELOPMENT_READINESS_REPORT.md).

## 16. Outstanding issues
| Priority | Issue |
|---|---|
| Blocking | Supervisor approval (B1) |
| Before report writing | Verify references; obtain the university report guidelines |
| Before Phase H | Confirm the ethics procedure for usability testing |
| Before Phase D | Render-check the diagrams; create a Python 3.12/3.13 environment for the application; decide on the PDF library |
| By W4 | Decide whether to pursue real data |
| Version control | Review the `pre-development` branch, then merge into `main` and push (not done; requires the author's authorisation) |

## 17. Recommended next phase
**Phase A completion → Phase C (data science research in Jupyter)**, in parallel with the Phase D project setup once approval is obtained:
1. Supervisor meeting to resolve B1.
2. Reference verification in Zotero, and drafting of Chapters 1–2.
3. Notebooks: clean the raw dataset (score against the reference and log), then EDA, then features, then LR and LogR under group CV, then the leakage demonstration.
4. Extract the tested analytics-core functions that will later back the FastAPI services.
