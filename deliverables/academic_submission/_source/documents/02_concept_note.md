---
doc_type: Concept Note
out: 02_concept_note/Concept_Note
statement: Concept note for a final-year research project, Department of Computer Science, Faculty of Science, Egerton University
compact: yes
---

::body

# Title

**School-Level Performance and Resource Allocation Analytics System** (SPRAAS)

Prepared by Hashim Baya Nassoro (Registration Number S13/02928/23), Department of Computer Science, Faculty of Science, under the supervision of Dr. Bosire.

# Background

Education systems allocate scarce resources, such as teachers, classrooms, textbooks, infrastructure and funding, across many schools, and how these resources are distributed affects whether learners have equitable opportunities to learn. SDG 4 commits countries to inclusive and equitable quality education, and several of its indicators are school-level resource measures, such as basic services in schools (4.a.1) and teachers with the minimum required training (4.c.1) (United Nations, 2015; UNESCO Institute for Statistics, n.d.-a, n.d.-b).

School-level data on enrollment, staffing, facilities, finance and examination results is routinely collected in many countries, but turning it into dependable evidence is hard. Data is often incomplete or inconsistent, analysis is commonly manual, and the evidence on how resources relate to outcomes is mixed and context-dependent (Hanushek, 1997; Hedges, Laine & Greenwald, 1994; Glewwe et al., 2013). Kenyan field experiments show that resource effects can be heterogeneous (Glewwe, Kremer & Moulin, 2009; Duflo, Dupas & Kremer, 2015). Careful, transparent and reproducible analysis is therefore needed rather than simple rules of thumb.

# Problem Statement

Education stakeholders who must prioritise support for schools often lack a tool that (1) assesses the quality of school-level datasets before use, (2) describes resource disparities across schools, locations and school categories, (3) quantifies the statistical association between resources and examination performance, (4) flags schools at risk of underperformance with probabilities and explanations rather than opaque labels, and (5) does so reproducibly, with an audit trail of every cleaning and modelling decision. Without such a tool, analysis is manual, slow, hard to reproduce and vulnerable to undetected data errors that distort conclusions.

# Proposed Solution

A web-based **decision-support system** that guides a user through a transparent analytical workflow on school-level data:

**Upload → Validate → Clean → Explore (EDA) → Engineer features → Train models → Evaluate → Predict scores → Classify risk → Compare schools → Report**

- **Linear Regression** predicts a school's mean examination score from resource indicators.
- **Logistic Regression** estimates the probability that a school is in the bottom quartile of its academic-year × education-level cohort (the approved underperformance definition) and flags it for review.
- Every stage records what was done (dataset versions, cleaning logs, model configurations and metrics), so analyses can be repeated and audited.
- Outputs are **evidence for human decision-makers**. The system does not allocate resources automatically, does not rank schools officially and does not make causal claims.

The planned technology is a Next.js/React front end, a FastAPI/Python back end with pandas and scikit-learn, and PostgreSQL. Three user roles are supported: Analyst, Viewer and Administrator.

# Objectives

**General objective.** To develop and evaluate a web-based decision-support system that analyses school-level educational data to identify resource disparities, predict mean examination performance using Linear Regression, and classify schools at risk of underperformance using Logistic Regression, in support of evidence-based resource planning aligned with SDG 4.

**Specific objectives.**

- **SO1:** To review literature on school resources and performance, educational data mining, and regression-based prediction and risk classification, and to derive a conceptual framework.
- **SO2:** To prepare a documented school-level dataset and to design and implement validation and cleaning procedures with an audit trail.
- **SO3:** To analyse resource disparities and resource–performance associations through EDA and statistical testing.
- **SO4:** To develop and evaluate a Linear Regression model that predicts school mean examination score.
- **SO5:** To develop and evaluate a Logistic Regression model that classifies schools at risk of underperformance.
- **SO6:** To design, implement and test a web-based system that integrates dataset management, validation, cleaning, EDA, feature engineering, modelling, prediction, comparison and reporting.

# Research Questions

- **RQ1:** How are educational resources distributed across schools, and what disparities exist by county/region, urban/rural location, ownership and education level?
- **RQ2:** Which school-level resource indicators are statistically associated with mean examination performance, and how strongly?
- **RQ3:** How accurately can Linear Regression predict school mean examination scores for (a) schools not seen in training and (b) future years of already-observed schools?
- **RQ4:** How effectively can Logistic Regression identify schools at risk of underperformance (bottom quartile of their year × level cohort)?
- **RQ5:** How do data-quality problems affect the reliability of educational analytics and model results?
- **RQ6:** How can a web-based decision-support system make this workflow accessible and usable for education stakeholders while communicating limitations?

# Significance

The system would give planning officers and analysts faster, repeatable data-quality assessment with an audit trail, clear evidence of resource disparities, and transparent risk flags to prioritise *investigation*. Researchers and educators gain a reproducible pipeline and a documented synthetic benchmark dataset with ground truth for cleaning. Academically, the project integrates Software Engineering and Data Science within a full SDLC, and it supports evidence-based planning towards SDG 4 targets 4.5, 4.a and 4.c (UNESCO, 2016).

# Scope

**In scope:** school-level (aggregate) data, one record per school per year; CSV upload, validation, logged cleaning and versioning; EDA and disparity analysis; feature engineering; Linear and Logistic Regression with group-aware or temporal validation; prediction, risk classification and school comparison; PDF and CSV reports; role-based access and an audit log; the synthetic dataset with its documentation.

**Out of scope:** learner-level or personally identifiable data; automatic allocation of funds, teachers or materials and official rankings; causal inference; advanced machine-learning models beyond comparison baselines; integration with live government systems; mobile native applications.

# Methodology

The project follows **design-science research** (Hevner et al., 2004; Peffers et al., 2007), producing and evaluating an artefact, and a quantitative data science strategy based on **CRISP-DM** (Chapman et al., 2000).

- **Data.** A supervisor-approved **synthetic dataset**: 100,000 school-year records (11,081 schools, 47 Kenyan counties, 2015–2024, 61 columns), with a raw version containing 32 documented types of data-quality problem and a clean reference version for scoring the cleaning. It is plausible but not calibrated to official statistics; no data is collected from schools or people.
- **Analysis.** Data understanding and cleaning; EDA and disparity metrics with non-parametric tests; documented resource features; Linear Regression (MAE, RMSE, R², residual diagnostics, coefficients with confidence intervals); Logistic Regression (precision, recall, F1, ROC-AUC, PR-AUC, confusion matrix, a threshold chosen on validation data).
- **Validation.** School-grouped cross-validation for unseen schools, temporal splits for future years, naive baselines, a leakage audit and subgroup error analysis.
- **System.** Requirements in an approved SRS (111 functional and 23 non-functional requirements), a layered architecture, and 89 traced test cases; usability sessions only after the Egerton University ethics procedure has been followed.
- **Interpretation.** Associations, predictions and causal claims are kept apart (Shmueli, 2010); results on synthetic data demonstrate the method, not facts about real schools.

# Expected Outcomes

1. A tested web-based decision-support system implementing all Must requirements.
2. Reproducible analysis notebooks answering RQ1–RQ5 on the synthetic data.
3. A measured account of how data-quality problems affect analysis and models.
4. A documented synthetic benchmark dataset with generator and validator.
5. A final report and defence that state the limits of synthetic data and correlational evidence.

No model performance figures are promised in advance; they will be reported after the analysis is done.

# References {-}

::references
