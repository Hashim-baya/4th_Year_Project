---
doc_type: Software Requirements Specification
subtitle: Approved baseline, version 1.1
out: 04_software_requirements_specification/Software_Requirements_Specification
version: Document 4 of the academic submission package · Source: pre_development/04_requirements (SRS v1.1, USE_CASES, RTM)
---

# Document Information

This Software Requirements Specification (SRS) defines what the School-Level Performance and Resource Allocation Analytics System (SPRAAS) must do. Its structure is adapted from ISO/IEC/IEEE 29148:2018. The project supervisor has approved it as **version 1.1**. Requirement identifiers (FR-xx-nn, NFR-xx-nn, UC-nn, TC-xx-nn) are the same as in the repository and must not be renumbered.

Table: Revision history of the SRS

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-03 | Pre-development baseline |
| 1.1 | 2026-12-03 | Supervisor approval recorded. FR-DC-02 refined: the conflict-resolution rule "keep the record consistent with its component totals" was added, because the dataset verification showed that "keep first" retains the inserted conflicting copy in 102 of 200 cases. References updated to OWASP Top 10:2025. No requirement was added or removed; the counts are unchanged |

Priorities use the MoSCoW scheme: **M**ust, **S**hould, **C**ould and **W**on't (this release). The baseline contains 111 functional requirements (75 Must, 31 Should, 5 Could) and 23 non-functional requirements.

> **Data notice.** The system is developed and evaluated with a **synthetic** dataset of school-year records. No real school, learner or teacher data is used. Model outputs support human decisions; the system does not allocate resources automatically and does not establish causal effects.

> References in the form "FILE.md §n" point to the project's repository documents, which hold the full design detail.

::toc
::lot
::lof
::body

::include pre_development/04_requirements/SRS.md sections=1 shift=-1

::include pre_development/04_requirements/SRS.md sections=2 shift=-1

::include pre_development/04_requirements/SRS.md sections=3 shift=-1

::include pre_development/04_requirements/SRS.md sections=4 shift=-1

# External Interface and Data Requirements

::include pre_development/04_requirements/SRS.md sections=5,6 level=2

::include pre_development/04_requirements/SRS.md sections=7 level=2

# Use Cases

The use case diagram is shown in Figure 6.1. The detailed specifications follow. Actors: **Analyst** (primary), **Viewer**, **Administrator** and **System** (background jobs). Common precondition for all use cases: the actor is authenticated and authorised for the role named.

::figure uml_use_case | UML use case diagram: actors, the 13 use cases and their include and extend relationships

::include pre_development/04_requirements/USE_CASES.md shift=-1

# Constraints and Assumptions

The design and implementation constraints and the assumptions and dependencies are specified in Sections 2.4 and 2.5. The project-level constraints that bound the requirements are summarised below from the Project Initiation Document.

::include pre_development/01_project_initiation/PROJECT_INITIATION_DOCUMENT.md sections=10,11 level=2

# Acceptance Criteria

Each Must and Should requirement has an acceptance criterion in the traceability matrix (Chapter 9) and at least one test case in the Testing and Quality Assurance Plan. The release-level criteria are as follows.

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=4 level=2

> The SUS instrument and its benchmark of 68 must be cited from a verified source before the criterion is reported (see the References still to be sourced in docs/REFERENCES.md §4). Usability sessions with participants also require the Egerton University ethics procedure (open item E1).

::include pre_development/01_project_initiation/PROJECT_INITIATION_DOCUMENT.md sections=13 level=2

# Requirements Traceability

::include pre_development/04_requirements/REQUIREMENTS_TRACEABILITY_MATRIX.md keep_intro level=2

# References {-}

::references
