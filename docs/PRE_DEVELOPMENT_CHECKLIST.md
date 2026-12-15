# Pre-Development Checklist

A deliverable checklist for the pre-development package. For readiness *judgements* (complete, needs review, blocking), see [PRE_DEVELOPMENT_READINESS_REPORT.md](../pre_development/13_readiness/PRE_DEVELOPMENT_READINESS_REPORT.md).

## Phase 1 — Initiation
- [x] Project Initiation Document
- [x] Problem Analysis (claims classified as established / requires verification / design reasoning)
- [x] Project Justification
- [x] Stakeholder Analysis (register, power–interest grid, roles)

## Phase 2 — Research
- [x] Research questions and objectives (+ title evaluation, alignment matrix)
- [x] Literature review framework
- [x] Literature search strategy (+ reference verification register)
- [x] Research gap analysis (confirmed vs candidate gaps)
- [x] Conceptual framework (diagram + operationalisation)
- [x] Research methodology (design-science research + CRISP-DM)
- [x] Cited references verified (bibliographic + abstract level; [REFERENCES.md](REFERENCES.md))
- [ ] Full-text reading; open points (Coleman et al., 1966; Harris et al., 2020); SUS source
- [ ] Literature review chapter written

## Phase 3 — Feasibility
- [x] Technical, operational, economic (estimates), schedule and data feasibility
- [x] Project timeline (Gantt)

## Phase 4 — Requirements
- [x] SRS (functional by module, NFRs with measurable criteria)
- [x] Requirements Traceability Matrix
- [x] Use cases UC-01 … UC-13
- [x] Supervisor approval of the scope, objectives and SRS v1.1 (recorded 2026-12-03)

## Phase 5 — System analysis
- [x] System analysis (as-is, to-be, roles, business rules)
- [x] System workflow (with iteration paths)
- [x] Analysis diagrams (activity, state)

## Phase 6 — System design
- [x] Architecture (+ technology responsibilities)
- [x] Architecture diagrams
- [x] DFD context and Level 1
- [x] UML: use case, activity, 3 sequence diagrams, component, class
- [x] Database design (ERD, constraints, normalisation)
- [x] API specification
- [x] Diagram captions and static syntax check (28 diagrams)
- [ ] Diagrams render-checked

## Phase 7 — Dataset
- [x] `generate_dataset.py` (seeded, configurable size 50k–150k, raw + reference + log)
- [x] `validate_dataset.py` (schema, types, missing, duplicates, ranges, categories, logic, derived, geography, targets, ML suitability)
- [x] Raw dataset: 101,000 × 61
- [x] Reference dataset: 100,000 × 61
- [x] Injection log (114,740 entries)
- [x] `dataset_schema.json`
- [x] `DATA_DICTIONARY.md` (generated from the schema specification)
- [x] `DATASET_GENERATION_REPORT.md`
- [x] `DATASET_QUALITY_REPORT.md`
- [x] `DATASET_PREVIEW.md` (generated)
- [x] `DATASET_USAGE_GUIDE.md`
- [x] `validation_report.md` (+ JSON results)
- [x] Reproducibility verified (identical hashes on re-run; repeated 2026-12-03)
- [x] Independent integrity check (`verify_dataset_integrity.py`, 31/31)
- [x] Synthetic-dataset approach and underperformance definition approved

## Phase 8 — Data science
- [x] Data science methodology
- [x] ML data preparation plan (group and temporal splitting, leakage rules)
- [x] Feature engineering plan
- [x] Modelling plan (LR, LogR, threshold policy)
- [x] Model evaluation plan
- [x] Notebook plan 01–08 and workflow diagram
- [x] Preliminary synthetic-data results labelled and documented

## Phases 9–14
- [x] UI/UX requirements and design, sitemap, wireframes
- [x] Security, privacy and ethics
- [x] Testing and QA plan with sample test cases
- [x] Implementation plan, risk register, milestones, development environment plan
- [x] Final report structure (template + proposed formatting defaults)
- [x] Readiness report (final) and documentation audit report
- [ ] Egerton University report guidelines obtained; plan mapped to real dates
- [ ] Egerton University ethics procedure obtained (E1)
- [ ] Python 3.12/3.13 repaired or installed for the application (T1)
- [x] Package committed to Git in staged commits (branch `pre-development`, not pushed)
- [x] Completion report (`pre_development/13_readiness/PRE_DEVELOPMENT_COMPLETION_REPORT.md`)
- [ ] Branch reviewed by the author; merged into `main` and pushed (requires the author's authorisation)
