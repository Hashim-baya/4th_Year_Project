# Project Timeline (Estimated)

**Basis:** 32 working weeks of part-time effort (≈ 15–20 h per week) by one student. Weeks are relative ("W1" = project start). Map them to the university calendar once the official submission and defence dates are known. Week 0 is the pre-development phase covered by this package.

## 1. Gantt chart

```mermaid
gantt
    %% third value = end week (dateFormat X)
    title School Performance & Resource Allocation Analytics — Estimated Plan
    dateFormat  X
    axisFormat  W%s
    section A Research & documentation
    Proposal, literature review, SRS sign-off      :a1, 0, 4
    section B Dataset preparation
    Dataset generation, validation, docs (done)    :done, b1, 0, 1
    Real-data sourcing decision                    :b2, 1, 4
    section C Data science research
    Cleaning & EDA notebooks                       :c1, 4, 7
    Feature engineering & models                   :c2, 7, 10
    Evaluation & findings write-up                 :c3, 10, 11
    section D/E Backend & database
    Project setup, schema, dataset APIs            :d1, 9, 11
    Validation & cleaning services                 :d2, 11, 14
    EDA, features, ML, prediction, reports APIs    :d3, 14, 18
    section F Frontend
    Layout, dashboard, dataset pages               :f1, 12, 15
    Cleaning, EDA, training, prediction, reports UI:f2, 15, 20
    section G Integration
    End-to-end integration                         :g1, 18, 21
    section H Testing
    System, performance, security, usability tests :h1, 21, 24
    section I Deployment
    Deployment & monitoring                        :i1, 23, 25
    section J Documentation & defence
    Final report, user manual                      :j1, 22, 29
    Presentation & defence preparation             :j2, 29, 31
    Buffer                                         :crit, buf, 29, 32
```

*Figure 1. Project Gantt chart (relative weeks; no calendar dates are assumed).*

## 2. Milestones

| Milestone | Target week | Depends on |
|---|---|---|
| M0 Pre-development package complete | W0 | — |
| M1 Proposal and SRS approved (scope and SRS approval obtained; see note) | W4 | M0 |
| M2 DS research findings (notebooks) | W11 | M1, dataset |
| M3 Vertical slice (upload → validation, end-to-end) | W14 | M1 |
| M4 Feature-complete back end | W18 | M3, M2 |
| M5 Feature-complete front end and integration | W21 | M4 |
| M6 Testing complete | W24 | M5 |
| M7 Deployed demonstration | W25 | M6 |
| M8 Final report submitted | W29 | M6 |
| M9 Defence | W31–32 | M8 |

**Note (2026-12-03).** The supervisor has approved the scope, objectives, requirements (SRS), synthetic-dataset approach and underperformance definition. M1 is therefore partly achieved. Still outstanding for M1: the full-text literature review (Chapter 2 draft) and the formal proposal document if the department requires one.

Details are in [PROJECT_MILESTONES.md](../11_project_management/PROJECT_MILESTONES.md).

## 3. Critical path

M1 → DS research (C) → ML and reporting services (D) → integration (G) → testing (H) → final report (J).

Slack exists in front-end polish, deployment and "Could" requirements. These are the first items to cut if the schedule slips.

## 4. Schedule risk controls

- A fortnightly supervisor check against milestones.
- A vertical slice by W14 to expose integration risks early.
- A three-week buffer before submission.
- Explicit de-scoping order: (1) column-mapping UI, (2) SHAP explanations, (3) model comparison with extra baselines, (4) PDF styling.
