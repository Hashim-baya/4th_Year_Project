# Project Implementation Plan

**Methodology.** An iterative, incremental approach (time-boxed, two-week iterations, Scrum-like for one developer) on top of a documented SDLC baseline. Each iteration ends with a demonstrable increment and a supervisor check-in. Durations are **estimates** for one student working about 15–20 h per week. See the Gantt chart in [PROJECT_TIMELINE.md](../03_feasibility/PROJECT_TIMELINE.md).

| Phase | Weeks (est.) | Duration |
|---|---|---|
| A Academic research and documentation | W0–W4 (continuing) | 4 weeks + ongoing |
| B Dataset preparation | W0–W4 | ✔ mostly complete |
| C Data science research | W4–W11 | 7 weeks |
| D Back-end development | W9–W18 | 9 weeks (overlaps) |
| E Database development | W9–W13 | 4 weeks (within D) |
| F Front-end development | W12–W20 | 8 weeks |
| G Integration | W18–W21 | 3 weeks |
| H Testing | W21–W24 (+ continuous) | 3 weeks |
| I Deployment | W23–W25 | 2 weeks |
| J Documentation and defence | W22–W31 | 9 weeks (overlaps) |
| Buffer | W29–W32 | 3 weeks |

---

## Phase A — Academic research and documentation
| Item | Detail |
|---|---|
| Status (2026-12-03) | **Supervisor approval obtained** for the scope, objectives, requirements (SRS v1.1), synthetic-dataset approach and underperformance definition. Seed references verified bibliographically and at abstract level ([REFERENCES.md](../../docs/REFERENCES.md)). Remaining: the structured search, full-text reading, the Chapter 2 draft and the Egerton University report guidelines |
| Activities | Refine the research problem; run the literature search and verification; write the literature review; finalise objectives and RQs; write the proposal; supervisor sign-off of the SRS (done) |
| Deliverables | Approved proposal; Chapter 2 draft; verified reference list; signed-off SRS v1.x (v1.1 approved) |
| Dependencies | Pre-development package (this repository) |
| Risks | Unverifiable references; scope disagreements |
| Completion criteria | Supervisor approval; ≥ 30 verified sources; reference verification register complete |

## Phase B — Dataset preparation
| Item | Detail |
|---|---|
| Activities | ✔ Synthetic dataset generated, validated, independently integrity-checked (31/31) and documented. ✔ Synthetic-dataset approach approved by the supervisor. **Optional:** seeking real data is not required for the approved scope; if pursued, it needs permissions and ethics clearance, and the real schema must be mapped to the canonical one |
| Deliverables | ✔ Raw and reference CSVs, schema, dictionary, generator, validator, reports. Real-data decision memo |
| Dependencies | — (approval obtained) |
| Risks | Real-data access delays (mitigation: the synthetic data is sufficient for all deliverables) |
| Completion criteria | ✔ Met: the approved synthetic dataset is the basis for Phases C–H |

## Phase C — Data science research (Jupyter)
| Item | Detail |
|---|---|
| Activities | Data understanding → cleaning (scored against the reference) → EDA and disparity analysis → feature engineering → Linear Regression → Logistic Regression → evaluation (group, temporal, subgroup, leakage demonstration) → findings |
| Deliverables | Notebooks 01–08 as listed in [DATA_SCIENCE_METHODOLOGY.md §8.0](../07_data_science/DATA_SCIENCE_METHODOLOGY.md#80-research-workflow-and-notebook-plan), starting with `notebooks/01_data_understanding.ipynb`; cleaning-accuracy table; EDA figures; model evaluation tables; a findings memo; **the analytics-core functions extracted into a Python package with unit tests** |
| Entry criteria | ✔ Approved scope and underperformance definition; ✔ verified dataset (validator 43/43 on the reference file; integrity check 31/31); ✔ methodology documented; ✔ Python environment with pandas, scikit-learn, statsmodels and JupyterLab available ([DEVELOPMENT_ENVIRONMENT_PLAN.md](DEVELOPMENT_ENVIRONMENT_PLAN.md) §1a) |
| Dependencies | Phase B; the DS methodology documents |
| Risks | Notebook code not portable; leakage mistakes |
| Completion criteria | Models beat baselines under group CV; the leakage audit passes; the core functions have ≥ 80% coverage |

## Phase D — Back-end development (FastAPI)
| Item | Detail |
|---|---|
| Activities | Project setup (structure, config, lint, CI) → auth and users → dataset APIs and file store → validation service → cleaning service → EDA endpoints → feature registry → training jobs → evaluation endpoints → prediction and classification → comparison → reporting (PDF) |
| Deliverables | API meeting the [API specification](../06_system_design/API_SPECIFICATION.md); OpenAPI docs; unit, integration and API tests |
| Dependencies | Phase C core functions; Phase E schema |
| Risks | Long-running jobs; PDF library issues |
| Completion criteria | All "Must" endpoints implemented with tests; vertical slice by W14 |

## Phase E — Database development (PostgreSQL)
| Item | Detail |
|---|---|
| Activities | Implement the logical schema with SQLAlchemy models and Alembic migrations; constraints, indexes, immutability trigger; seed feature definitions; backup script |
| Deliverables | Migrations; ORM models; repository layer; seed data |
| Dependencies | [DATABASE_DESIGN.md](../06_system_design/DATABASE_DESIGN.md) |
| Risks | Schema churn |
| Completion criteria | Migrations apply cleanly from empty; integration tests pass |

## Phase F — Front-end development (Next.js)
| Item | Detail |
|---|---|
| Activities | App shell, auth, navigation → dashboard → dataset management and inspection → validation and cleaning UI → EDA → features → training → evaluation → predictions → comparison → reports → admin |
| Deliverables | Pages per the [UI/UX design](../08_ui_ux/UI_UX_REQUIREMENTS_AND_DESIGN.md); component tests |
| Dependencies | Stable API contracts (generated TypeScript client) |
| Risks | Chart performance; scope of UI polish |
| Completion criteria | All "Must" UI flows work against the real API; empty, error and loading states implemented |

## Phase G — Integration
| Item | Detail |
|---|---|
| Activities | Front end ↔ back end end-to-end; database and file store integration; full pipeline on the synthetic raw data; model integration (activation, prediction) |
| Deliverables | Passing Playwright end-to-end tests TC-E2E-01…03 |
| Dependencies | D, E, F |
| Risks | Contract mismatches (mitigation: generated client, contract tests) |
| Completion criteria | The E2E suite is green in CI |

## Phase H — Testing
| Item | Detail |
|---|---|
| Activities | Complete unit and integration coverage; system tests; performance (PERF NFRs); security (ZAP, audits, authorisation tests); usability sessions (SUS); accessibility (axe); acceptance with the supervisor |
| Deliverables | Test report with the actual results filled in; defect log; SUS results |
| Dependencies | G |
| Risks | Recruiting usability participants |
| Completion criteria | Exit criteria in the [test plan §4](../10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md#4-entry-and-exit-criteria) |

## Phase I — Deployment
| Item | Detail |
|---|---|
| Activities | Environment configuration (secrets, CORS, HTTPS); host the back end and database; host the front end; migrate and seed; upload the demo dataset; basic monitoring (uptime check, error logs); Docker Compose fallback |
| Deliverables | Live demo URL; deployment guide; backup and restore evidence |
| Dependencies | H |
| Risks | Free-tier limits (cold starts, storage) |
| Completion criteria | Demo reachable; smoke tests pass on the deployed environment |

## Phase J — Documentation and defence preparation
| Item | Detail |
|---|---|
| Activities | Final report (per [FINAL_REPORT_STRUCTURE.md](../12_academic_documentation/FINAL_REPORT_STRUCTURE.md)); user manual; technical documentation; testing report; deployment documentation; slides; demo script and rehearsal; anticipated questions |
| Deliverables | Submitted report; slides; demo video (backup) |
| Dependencies | C–I results |
| Risks | Late writing (mitigation: write chapters progressively from W4) |
| Completion criteria | Submission before the deadline; rehearsed defence |

## Iteration cadence
- Two-week iterations with a backlog in GitHub Projects (issues labelled with FR IDs).
- Definition of Done: code + tests + docs updated + CI green + RTM status updated.
