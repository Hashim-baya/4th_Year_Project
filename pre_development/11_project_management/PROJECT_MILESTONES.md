# Project Milestones

Durations are estimates. Week numbers are relative to the project start (see [PROJECT_TIMELINE.md](../03_feasibility/PROJECT_TIMELINE.md)).

| ID | Milestone | Deliverables | Dependencies | Completion criteria | Est. duration | Target |
|---|---|---|---|---|---|---|
| M0 | Pre-development package complete | This repository: documentation for SDLC phases 1–14, synthetic dataset, generator, validator, reports | — | Files generated and verified; readiness report written | — | W0 ✔ |
| M1 | Proposal and requirements approved | Proposal; SRS v1.x signed off; verified literature list (≥ 30); real-data decision | M0 | Written supervisor approval | 4 weeks | W4 · **partly met:** scope, objectives, SRS v1.1, synthetic data and the underperformance definition approved (recorded 2026-12-03); 44 references verified bibliographically. Open: Chapter 2 draft and full-text reading; file the written approval |
| M2 | Data science research complete | Notebooks 01–08 (data understanding, cleaning, EDA, features, LR, LogR, evaluation, interpretation); findings memo; analytics-core package + tests | M1 | Models beat baselines under group CV; leakage audit passed; ≥ 80% core coverage | 7 weeks | W11 |
| M3 | Vertical slice | Upload → validation working end-to-end (UI + API + DB + files) | M1, start of D/E/F | Demo to the supervisor; TC-DM-01, TC-DV-02 pass | 5 weeks (overlaps M2) | W14 |
| M4 | Back end feature-complete | All "Must" endpoints; API tests | M2, M3 | API test suite green; OpenAPI matches the specification | 4 weeks | W18 |
| M5 | Front end and integration complete | All "Must" pages integrated | M4 | TC-E2E-01…03 pass | 3 weeks | W21 |
| M6 | Testing complete | Test report; performance, security, usability, accessibility results | M5 | Exit criteria met | 3 weeks | W24 |
| M7 | Deployed demonstration | Live URL or Docker Compose package; deployment guide | M6 | Smoke tests pass in the deployed environment | 1–2 weeks | W25 |
| M8 | Final report submitted | Report, user manual, technical docs, appendices | M6 (results), progressive writing | Submitted on time; similarity check passed | 7 weeks (overlaps) | W29 |
| M9 | Defence | Slides, demo script, rehearsal, backup video | M7, M8 | Defence delivered | 2 weeks | W31–W32 |
