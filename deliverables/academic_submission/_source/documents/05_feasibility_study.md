---
doc_type: Feasibility Study
out: 05_feasibility_study/Feasibility_Study
compact: yes
version: Document 5 of the academic submission package · Sources: pre_development/03_feasibility, pre_development/09_security, pre_development/11_project_management
---

# Document Information

This document assesses whether the School-Level Performance and Resource Allocation Analytics System (SPRAAS) can be delivered as a final-year project: technically, operationally, economically, within the schedule, with the available data, and within legal and ethical limits. It also summarises the main project risks and states the conditions for proceeding. The content is taken from the approved pre-development documentation.

> **Data notice.** The project uses a **synthetic** dataset; no real school, learner or teacher data is collected. Cost figures are planning estimates in Kenya shillings, not quotations.

> References in the form "FILE.md §n" point to the project's repository documents.

::toc
::lot
::lof
::body

::include pre_development/03_feasibility/FEASIBILITY_STUDY.md sections=1-5 shift=-1

# Legal and Ethical Feasibility

The project processes only synthetic, school-level aggregate data, so no personal data about learners or teachers is collected. The relevant legal framework (the Data Protection Act, 2019) and the research-ethics position are summarised below from the approved security and ethics plan.

::include pre_development/09_security/SECURITY_PRIVACY_AND_ETHICS.md sections=1,2,12 level=2

# Risk Summary

The full risk register is in the Implementation and Management Plan (Document 7). The register below is the approved version.

::include pre_development/11_project_management/PROJECT_RISK_REGISTER.md level=2

# Conclusion and Conditions for Proceeding

::include pre_development/03_feasibility/FEASIBILITY_STUDY.md sections=6 level=2

The approved pre-development assessment concluded that the project is feasible as scoped. Data science experimentation (Phase C) can begin. Application development waits for the tested analytics core and for the repair of the Python 3.12/3.13 environment (item T1). Usability sessions with participants wait for the Egerton University ethics procedure (item E1).

# References {-}

::references
