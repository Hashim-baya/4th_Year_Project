---
doc_type: Project Summary
out: 12_supporting_materials/Project_Summary
compact: yes
---

::body

# Project at a Glance

Table: Project summary

| Item | Summary |
|---|---|
| Title | School-Level Performance and Resource Allocation Analytics System (SPRAAS) |
| Student | Hashim Baya Nassoro (Registration Number S13/02928/23) |
| Institution | Department of Computer Science, Faculty of Science, Egerton University |
| Degree programme | BSc Computer Science |
| Supervisor | Dr. Bosire |
| Type | Final-year Computer Science project combining Software Engineering and Data Science |
| Status | Pre-development complete; scope, objectives, requirements (SRS v1.1), synthetic-dataset approach and underperformance definition approved by the supervisor. No application code has been written |
| Data | Supervisor-approved **synthetic** dataset: 100,000 school-year records, 11,081 schools, 47 Kenyan counties, 2015–2024, 61 columns; raw version with 32 documented data-quality issue types |
| Methods | Design-science research; CRISP-DM; EDA; Linear Regression (score prediction); Logistic Regression (underperformance risk); grouped and temporal validation |
| Planned technology | Next.js/React, FastAPI/Python (pandas, scikit-learn), PostgreSQL |
| Duration | About 32 weeks of part-time work (relative weeks; not yet mapped to the academic calendar) |

# Problem

Education planners must decide how to distribute scarce resources (teachers, classrooms, textbooks, infrastructure, funding) across schools. School-level data exists but is often incomplete or inconsistent and analysed manually, and the evidence on how resources relate to outcomes is mixed. Stakeholders lack a tool that checks data quality, shows resource disparities, quantifies resource–performance associations, flags schools at risk of underperformance with probabilities and explanations, and does all this reproducibly with an audit trail.

# Proposed Solution

A web-based **decision-support system** that guides a user through: upload → validate → clean → explore → engineer features → train → evaluate → predict scores → classify risk → compare schools → report. Every step is versioned and logged. Outputs are evidence for human decision-makers: the system does **not** allocate resources automatically, does not rank schools officially and does not make causal claims.

# Objectives and Research Questions

**General objective:** to develop and evaluate a web-based decision-support system that analyses school-level educational data to identify resource disparities, predict mean examination performance using Linear Regression, and classify schools at risk of underperformance using Logistic Regression, in support of evidence-based resource planning aligned with SDG 4.

Six specific objectives (SO1–SO6) cover the literature review and conceptual framework, the dataset and its validation and cleaning, disparity and association analysis, the Linear Regression model, the Logistic Regression model, and the integrated web system. Six research questions (RQ1–RQ6) ask about resource disparities, resource–performance associations, the accuracy of score prediction, the effectiveness of risk classification, the effect of data quality, and the usability of the system. See the Objectives and Research Questions Summary.

# Key Definitions and Safeguards

- **Underperformance** (approved): mean examination score below the 25th percentile of the school's academic-year × education-level cohort. It flags schools for *review*; it does not measure an absolute standard.
- **Validation:** school-grouped cross-validation for unseen schools and temporal splits for future years, with naive baselines and a leakage audit.
- **Interpretation:** coefficients are conditional associations, not effects; results on synthetic data demonstrate the method and the system, not facts about Kenyan schools.
- **Preliminary check:** a verification run gave R² ≈ 0.64 and ROC-AUC ≈ 0.89 on the clean reference file. These are not research findings.

# Deliverables and Requirements

The approved SRS has 111 functional requirements (75 Must, 31 Should, 5 Could) and 23 non-functional requirements, 13 use cases and 89 traced test cases. The design specifies 17 database tables and 70 API endpoints. Planned deliverables: the web system, analysis notebooks 01–08, the documented dataset, the final report and the defence.

# Open Items

- Egerton University report and proposal guidelines (formatting here uses proposed defaults).
- **E1:** the Egerton University ethics procedure and approvals for usability sessions with participants (required before Phase H sessions).
- **T1:** repair of the Python 3.12/3.13 installation before application development.
- Mapping of the relative-week plan to the academic calendar.
