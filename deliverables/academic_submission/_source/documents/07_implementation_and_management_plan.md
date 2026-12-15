---
doc_type: Project Implementation and Management Plan
out: 07_project_management_plan/Implementation_and_Management_Plan
version: Document 7 of the academic submission package · Sources: pre_development/03_feasibility/PROJECT_TIMELINE.md, pre_development/11_project_management
---

# Document Information

This document plans the delivery of the School-Level Performance and Resource Allocation Analytics System (SPRAAS) as a final-year project. It sets out the implementation phases and their activities and deliverables, the milestones, the Gantt chart, the risk register, the resources and development environment, quality assurance, and how progress will be monitored and evaluated. All content is from the approved planning documents.

> **Schedule notice.** Week numbers are relative to the project start (W0). No calendar dates are assumed, because the plan has not yet been mapped to Egerton University's academic calendar (readiness item 27). Durations are estimates.

> References in the form "FILE.md §n" point to the project's repository documents.

::toc
::lot
::lof
::body

# Implementation Phases, Activities and Deliverables

::include pre_development/11_project_management/PROJECT_IMPLEMENTATION_PLAN.md

# Milestones

::include pre_development/11_project_management/PROJECT_MILESTONES.md level=2

# Timeline and Gantt Chart

::include pre_development/03_feasibility/PROJECT_TIMELINE.md

# Risk Register

::include pre_development/11_project_management/PROJECT_RISK_REGISTER.md level=2

# Resources and Development Environment

The project is delivered by one student developer under the supervisor's guidance. The cost estimates are in the Feasibility Study (Document 5). The tools, runtimes and conventions are as follows.

::include pre_development/11_project_management/DEVELOPMENT_ENVIRONMENT_PLAN.md

# Quality Assurance

Quality is assured by the test strategy in the Testing and Quality Assurance Plan (Document 8), by requirements traceability (SRS, Document 4), and by the conventions above: code review against the module dependency rules, a green build before merging, and documentation updated in the same commit as the change it describes. The release exit criteria are:

::include pre_development/10_testing/TESTING_AND_QUALITY_ASSURANCE_PLAN.md sections=4,5,8 level=2

# Monitoring and Evaluation

Progress is monitored against the milestones (Chapter 2) and the risk register (Chapter 4):

- each milestone has completion criteria, and its status is recorded in PROJECT_MILESTONES.md when reviewed;
- the risk register is reviewed at each supervisor meeting and at each milestone, as set out in its monitoring section;
- the requirements traceability matrix shows which requirements have passing tests, and gains a "Status / evidence" column during implementation;
- the iteration cadence in Chapter 1 sets the rhythm of planning, review and demonstration.

The project's outcome is evaluated against the success criteria of the Project Initiation Document:

::include pre_development/01_project_initiation/PROJECT_INITIATION_DOCUMENT.md sections=13 level=2

