# Pre-Development Readiness Report

**Assessment date:** 2026-12-03 · **Assessor:** project team (AI-assisted preparation; requires supervisor review)

**Rule applied.** An item is not marked COMPLETE merely because a document exists. COMPLETE means the deliverable was produced *and verified*. Items that depend on human approval or external evidence are marked as such.

Status legend: **COMPLETE** · **NEEDS REVIEW** (produced, awaiting human or academic review) · **INCOMPLETE** (work remains) · **BLOCKING** (development must not start until resolved)

## 1. Readiness checklist

| # | Area | Item | Status | Evidence / comment |
|---|---|---|---|---|
| 1 | Problem definition | Problem statement, scope, objectives | NEEDS REVIEW | PID, Problem Analysis. Kenya-specific contextual claims are explicitly marked "requires verification" |
| 2 | Problem definition | Supervisor approval of scope and title | **BLOCKING** | No approval recorded yet. Required before Phase D (MoSCoW scope, decision-support framing, optional subtitle) |
| 3 | Research objectives | General and specific objectives, RQs, alignment matrix | NEEDS REVIEW | RESEARCH_QUESTIONS_AND_OBJECTIVES.md; awaiting supervisor confirmation |
| 4 | Literature review | Framework, search strategy | COMPLETE | 22 themes, databases, keywords, criteria, verification register |
| 5 | Literature review | Seed references verified against sources | INCOMPLETE | 29 well-known seed references listed in the literature framework (plus legal and software citations in the verification register); **none yet checked against the originals** (DOIs, pages, claims). Not blocking for coding, but blocking for report submission |
| 6 | Literature review | Written review (Chapter 2) | INCOMPLETE | Planned for Phase A (W0–W4) |
| 7 | Literature review | Research gap confirmed | NEEDS REVIEW | Supported gaps G1–G3 vs candidate gaps C1–C5 pending the search |
| 8 | Requirements | SRS (75 Must / 31 Should / 5 Could FRs; 23 NFRs with measurable criteria) | NEEDS REVIEW | Internally consistent (counts verified by script); needs supervisor sign-off (see item 2) |
| 9 | Requirements | RTM | COMPLETE | Every Must and Should FR traces to an objective and a test case |
| 10 | Requirements | Use cases (13) | COMPLETE | Full specifications with alternative and exception flows |
| 11 | Dataset | Synthetic dataset generated (100,000 reference / 101,000 raw rows × 61 columns) | COMPLETE | Files exist; generation run in 14.6 s; byte-identical on re-run with the same seed |
| 12 | Dataset | Dataset validated | COMPLETE | `validate_dataset.py`: reference 43/43 checks PASS; raw problems detected in 33 checks and matched against the injection log |
| 13 | Dataset quality | Intentional issues documented with ground truth | COMPLETE | 114,740 logged injections across 32 types; quality report |
| 14 | Dataset | Realism vs real Kenyan data | NEEDS REVIEW | Distributions are plausible by design but **not calibrated** to official statistics (documented limitation) |
| 15 | Dataset | Decision on seeking real data | INCOMPLETE | A supervisor decision is needed by W4. Synthetic data is sufficient to proceed with development |
| 16 | Data science methodology | Cleaning, EDA, features, LR, LogR, evaluation, explainability plans | COMPLETE | 07_data_science (5 documents) |
| 17 | Data science methodology | Learnability and leakage sanity check | COMPLETE | GroupKFold baselines: LR R² 0.64, LogR ROC-AUC 0.89; max \|r\| feature–target 0.66 (no proxy) |
| 18 | Data science methodology | Underperformance definition accepted | NEEDS REVIEW | Cohort bottom-quartile rule justified and documented; the supervisor should confirm it versus an absolute threshold |
| 19 | Architecture | Architecture, components, technology responsibilities | COMPLETE | Modular monolith plus SPA; storage strategy justified |
| 20 | Architecture | Diagrams render correctly | NEEDS REVIEW | Mermaid and PlantUML written by hand; **not yet render-checked** in a Mermaid viewer (GitHub or VS Code preview) |
| 21 | UI/UX planning | Page specifications, sitemap, wireframes | COMPLETE | 13 pages specified with empty, error and loading states and accessibility |
| 22 | UI/UX planning | Validated with users | INCOMPLETE | No stakeholder or proxy walkthrough yet. Recommended before Phase F |
| 23 | Database planning | Conceptual and logical design, ERD, constraints, normalisation | COMPLETE | DATABASE_DESIGN.md (17 tables, 3NF with justified snapshots) |
| 24 | API planning | Endpoint specification | COMPLETE | 70 endpoints with inputs, outputs, validation and errors |
| 25 | Security | Security, privacy and ethics plan | COMPLETE | Upload hardening, RBAC + object-level authorisation, PII screening, responsible-ML controls |
| 26 | Security | Ethics requirements confirmed with the university | NEEDS REVIEW | Usability testing with people may require ethics clearance; check procedures |
| 27 | Testing | Test strategy and sample test cases | COMPLETE | 85 sample test cases with IDs traced in the RTM |
| 28 | Project management | Plan, milestones, risk register, environment plan | COMPLETE | 32-week estimate with a 3-week buffer; 17 risks |
| 29 | Project management | Mapping of the plan to the real academic calendar | INCOMPLETE | Week numbers are relative; real deadlines unknown |
| 30 | Technical feasibility | Stack suitability | COMPLETE | Dataset-scale operations measured (generation ≈ 15 s, validation with CV ≈ 24 s) |
| 31 | Technical feasibility | Application Python version | NEEDS REVIEW | The machine has Python 3.15.2. Recommend a 3.12 or 3.13 venv for the application (package support) |
| 32 | Technical feasibility | PDF library choice (WeasyPrint vs ReportLab) | NEEDS REVIEW | WeasyPrint needs native libraries on Windows; decide in a Phase D spike |
| 33 | Academic feasibility | Report structure | NEEDS REVIEW | Proposed template; **university guidelines not yet obtained** |
| 34 | Repository | Version control of the outputs | COMPLETE | Committed to the local branch `pre-development` in 12 staged commits (not pushed). The CSVs (38 MB, 38 MB, 6.5 MB) are tracked with normal Git (below GitHub's 50 MB warning and 100 MB limit); `.gitattributes` marks `*.csv` as `-text`, so their bytes and hashes survive checkout on any OS. Pushing and merging into `main` await the author's review |

## 2. Blocking issues

| ID | Issue | Why it blocks | Resolution |
|---|---|---|---|
| B1 | **No supervisor approval of scope, requirements and use of synthetic data** | Starting implementation against unapproved requirements risks rework and academic non-compliance | Present the PID, SRS (MoSCoW), the dataset strategy and the underperformance definition at the next supervisor meeting; record the approval (and any changes) in the SRS revision history |

No *technical* blocking issues were identified.

## 3. Items that block later milestones (not development start)
- Reference verification (item 5): must be complete before the report chapters are finalised.
- University report guidelines (item 33): must be obtained before writing Chapter 1.
- Ethics confirmation (item 26): must be in place before usability sessions (Phase H).

## 4. Overall assessment

**Status: NOT YET READY. Conditionally ready, pending one blocking item (B1).**

The technical foundation is in place and verified: requirements, design, data science methodology, and a validated, reproducible 100k-record dataset with ground truth for cleaning evaluation. Software development can begin as soon as the supervisor approves the scope and requirements (B1). Items marked NEEDS REVIEW should be addressed during Phase A (W0–W4) in parallel with the Phase D project setup.

## 5. Recommended immediate next steps
1. Supervisor meeting: approve the scope, SRS and dataset strategy; confirm the underperformance definition (resolves B1, items 3, 8, 18).
2. Render-check all Mermaid and PlantUML diagrams and fix any syntax issues (item 20).
3. Start literature verification in Zotero (items 5–7).
4. Obtain the university report guidelines and the ethics procedure (items 26, 33).
5. Review the `pre-development` branch commit by commit, then merge it into `main` and push when satisfied (item 34).
