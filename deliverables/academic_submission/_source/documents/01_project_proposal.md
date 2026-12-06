---
doc_type: Research Project Proposal
out: 01_project_proposal/Project_Proposal
chapter_label: yes
statement: A research project proposal submitted to the Department of Computer Science, Faculty of Science, Egerton University, in partial fulfilment of the requirements for the award of the degree of BSc Computer Science
---

# Declaration

I, **Hashim Baya Nassoro**, Registration Number **S13/02928/23**, hereby declare that this project proposal, titled **School-Level Performance and Resource Allocation Analytics System**, is my original academic work and has been prepared in partial fulfilment of the academic requirements of the Department of Computer Science, Faculty of Science.

I confirm that this work has not been submitted to any other institution for the award of a degree, diploma or other academic qualification. All sources of information used in preparing this work have been appropriately acknowledged and referenced.

I understand that plagiarism, fabrication of research findings and misrepresentation of information constitute academic misconduct.

**Student Name:** Hashim Baya Nassoro

**Registration Number:** S13/02928/23

Signature: ______________________________ Date: ____________________

# Supervisor's Approval

This project proposal is submitted for academic review under the supervision of Dr. Bosire, Department of Computer Science, Faculty of Science.

**Supervisor:** Dr. Bosire

Signature: ______________________________ Date: ____________________

# Abstract

Education systems must decide how to distribute scarce resources such as teachers, classrooms, textbooks, infrastructure and funding across many schools. School-level administrative data on these resources and on examination results is collected routinely, but turning it into dependable evidence is difficult. The data is often incomplete or inconsistent, analysis is usually manual, and the research evidence on how resources relate to learning outcomes is mixed and context-dependent. This proposal describes the School-Level Performance and Resource Allocation Analytics System (SPRAAS), a web-based decision-support system that guides a user through a transparent and reproducible analytical workflow on school-level data: upload, validation, cleaning, exploratory data analysis, feature engineering, Linear Regression to predict school mean examination scores, Logistic Regression to flag schools at risk of underperformance, school comparison and reporting. The project follows a design-science research approach, with a quantitative data science strategy based on CRISP-DM. Development and experimentation use a supervisor-approved **synthetic dataset** of 100,000 school-year records for 11,081 schools in the 47 Kenyan counties (2015–2024), which contains 32 documented types of data-quality problem with a clean reference version for scoring the cleaning. Models will be evaluated with school-grouped and temporal validation against naive baselines, using MAE, RMSE and R² for regression, and precision, recall, F1, ROC-AUC, PR-AUC and the confusion matrix for classification. A school is labelled as underperforming when its mean score is below the 25th percentile of its academic-year × education-level cohort. The system will present associations, predictions and risk flags with their uncertainty and limitations for human review. It will not allocate resources automatically, and it will not make causal claims. Because the data is synthetic, the results will demonstrate the method and the artefact rather than provide findings about real Kenyan schools. The expected outputs are a tested web application, reproducible analysis notebooks, a documented benchmark dataset and a final report.

**Keywords:** educational data mining; decision-support system; resource allocation; Linear Regression; Logistic Regression; data quality; synthetic data; SDG 4

::toc
::lot
::lof

# List of Abbreviations

| Abbreviation | Meaning |
|---|---|
| API | Application Programming Interface |
| CRISP-DM | Cross-Industry Standard Process for Data Mining |
| CSV | Comma-Separated Values |
| DFD | Data Flow Diagram |
| DSR | Design-Science Research |
| DSS | Decision-Support System |
| EDA | Exploratory Data Analysis |
| EDM | Educational Data Mining |
| EMIS | Education Management Information System |
| ERD | Entity Relationship Diagram |
| F1 | Harmonic mean of precision and recall |
| FR / NFR | Functional / Non-Functional Requirement |
| KES | Kenya Shillings |
| LR / LogR | Linear Regression / Logistic Regression |
| MAE / RMSE | Mean Absolute Error / Root Mean Squared Error |
| PR-AUC | Area under the Precision–Recall curve |
| PTR | Pupil–Teacher Ratio |
| R² | Coefficient of determination |
| ROC-AUC | Area under the Receiver Operating Characteristic curve |
| RQ / SO | Research Question / Specific Objective |
| RTM | Requirements Traceability Matrix |
| SDG | Sustainable Development Goal |
| SDLC | Software Development Life Cycle |
| SPRAAS | School-Level Performance and Resource Allocation Analytics System |
| SRS | Software Requirements Specification |
| SUS | System Usability Scale |

::body

# Introduction

## Background

Education systems allocate scarce resources, such as teachers, classrooms, textbooks, infrastructure and funding, across many schools. How these resources are distributed affects whether learners have equitable opportunities to learn. United Nations Sustainable Development Goal 4 (SDG 4) commits countries to "ensure inclusive and equitable quality education" (United Nations, 2015). Several of its global indicators are school-level resource measures. Indicator 4.a.1 is the proportion of schools offering basic services by type of service (electricity, internet and computers for pedagogical purposes, adapted infrastructure for learners with disabilities, basic drinking water, single-sex basic sanitation and basic handwashing facilities). Indicator 4.c.1 is the proportion of teachers with the minimum required qualifications, measured as the share of teachers who have received at least the minimum organised teacher training required nationally (UNESCO Institute for Statistics, n.d.-a, n.d.-b).

The project is set in the Kenyan context: its dataset uses the geography of Kenya's 47 counties. School-level administrative data on enrollment, staffing, facilities, finance and examination results is routinely collected in many countries. Kenyan field experiments show why such data must be analysed carefully: providing textbooks did not raise average test scores, and the gains were concentrated among pupils who were already high-achieving (Glewwe, Kremer & Moulin, 2009); hiring contract teachers reduced class sizes, but the learning gains depended on who taught the pupils and on how the school was governed (Duflo, Dupas & Kremer, 2015). Resource effects can therefore be heterogeneous, and the same input can be associated with different outcomes in different settings.

Turning school-level data into actionable evidence is hard. The data is often incomplete or inconsistent, analysis is commonly done by hand in spreadsheets, and the relationship between resources and outcomes is complex and confounded. The international literature on whether, and which, school resources are associated with learning outcomes is extensive and mixed (Hanushek, 1997; Hedges, Laine & Greenwald, 1994; Glewwe et al., 2013). That mix is itself an argument for careful, transparent and reproducible analysis rather than simple rules of thumb.

The purpose of school-level analytics in this setting is to make the evidence that planners already hold usable: to check that the data is fit for use, to show where resources are unevenly distributed, to describe how resources and examination performance move together, and to identify schools that may need a closer look. This project builds a web-based decision-support system for that purpose. It guides a user through the complete analytical workflow on school-level data and presents its outputs as evidence for human decision-makers, together with the data quality, uncertainty and limitations behind them.

## Statement of the Problem

Education stakeholders who must prioritise support for schools often lack a tool that:

1. assesses the **quality** of school-level datasets before they are used;
2. describes **disparities** in resources across schools, locations and school categories;
3. quantifies the **statistical association** between resources and examination performance;
4. **flags schools** that may be at risk of underperformance, with probabilities and explanations rather than opaque labels; and
5. does all of this **reproducibly**, with an audit trail of every cleaning and modelling decision.

Without such a tool, analysis is manual, slow and difficult to reproduce, and it is vulnerable to undetected data errors that can distort conclusions. Decisions may then rest on spreadsheet consolidation that is hard to audit, on formulas that use only a few indicators and may not reveal multi-dimensional deprivation, or on ad-hoc judgement that is difficult to justify. Because the evidence on resources and outcomes is mixed, simple rules derived from it are weakly supported, and predictive models built on such data can mislead if they are evaluated carelessly or read as causal. The problem this project addresses is therefore the absence of an integrated, transparent and reproducible tool that turns school-level resource and performance data into trustworthy decision-support evidence.

## Objectives

### General Objective

To develop and evaluate a web-based decision-support system that analyses school-level educational data to identify resource disparities, predict mean examination performance using Linear Regression, and classify schools at risk of underperformance using Logistic Regression, in support of evidence-based resource planning aligned with SDG 4.

### Specific Objectives

Table: Specific objectives and their measurable indicators of achievement

| ID | Specific objective | Measurable indicator of achievement |
|---|---|---|
| SO1 | To review literature on school resources and performance, educational data mining, and regression-based prediction and risk classification, and to derive a conceptual framework. | A literature review covering the 18 substantive themes of the literature framework; a conceptual framework diagram; at least 30 verified sources |
| SO2 | To prepare a documented school-level dataset and to design and implement validation and cleaning procedures with an audit trail. | Schema, data dictionary and validator delivered; at least 95% of injected issues in the cleanable categories detected; cleaning log reproduces the cleaned dataset |
| SO3 | To analyse resource disparities and resource–performance associations through EDA and statistical testing. | Disparity tables and plots for at least 5 resource indicators across at least 4 groupings; correlation matrix with confidence intervals |
| SO4 | To develop and evaluate a Linear Regression model that predicts school mean examination score. | MAE, RMSE and R² reported under group and temporal validation; better than the mean baseline; residual diagnostics documented |
| SO5 | To develop and evaluate a Logistic Regression model that classifies schools at risk of underperformance. | Recall, precision, F1, ROC-AUC, PR-AUC and confusion matrix reported; better than the baseline; threshold policy documented |
| SO6 | To design, implement and test a web-based system that integrates dataset management, validation, cleaning, EDA, feature engineering, modelling, prediction, comparison and reporting. | All "Must" requirements implemented; acceptance tests passed; SUS score of at least 68 |

## Research Questions

Table: Research questions, measures and linked objectives

| ID | Research question | Measurable via | Linked objective |
|---|---|---|---|
| RQ1 | How are educational resources (teachers, classrooms, learning materials, infrastructure, funding) distributed across schools, and what disparities exist by county/region, urban/rural location, ownership and education level? | Group medians and IQRs, disparity ratios (e.g., 90th/10th percentile), Kruskal–Wallis or ANOVA tests, effect sizes | SO3 |
| RQ2 | Which school-level resource indicators are statistically associated with mean examination performance, and how strongly? | Correlations with confidence intervals; standardised regression coefficients with confidence intervals | SO3, SO4 |
| RQ3 | How accurately can Linear Regression predict school mean examination scores from resource indicators for (a) schools not seen in training and (b) future years of already-observed schools? | MAE, RMSE and R² under GroupKFold and temporal splits, compared with a mean baseline | SO4 |
| RQ4 | How effectively can Logistic Regression identify schools at risk of underperformance (bottom quartile of their year × level cohort)? | Recall, precision, F1, ROC-AUC, PR-AUC, confusion matrix at pre-specified thresholds, compared with a majority/prior baseline | SO5 |
| RQ5 | How do data-quality problems affect the reliability of educational analytics and model results? | Detection and correction rates against the reference dataset; change in model metrics between raw-minimal, cleaned and reference data | SO2 |
| RQ6 | How can a web-based decision-support system make this workflow accessible and usable for education stakeholders while communicating limitations? | Requirements coverage (RTM), acceptance tests passed, task completion rate, SUS score | SO6 |

Because development and experimentation use the approved synthetic dataset, the answers to RQ1–RQ4 will demonstrate the **methodology and the capability of the system**. They will not be empirical findings about Kenyan schools. The same pipeline can answer the questions empirically if real data is later obtained with the necessary approvals. Three associational hypotheses will be examined in an exploratory way: H1, that pupil–teacher ratio and pupils per classroom are negatively associated with mean examination score; H2, that textbook-to-pupil ratio and infrastructure score are positively associated with it; and H3, that a resource-based Logistic Regression model identifies at-risk schools better than chance (ROC-AUC above 0.5, with a 95% confidence interval that excludes 0.5). They are not causal hypotheses.

## Justification

The project is worth undertaking for three reasons. First, it addresses a real decision problem: allocating limited educational resources equitably is a recurring public-sector task, and better information about where resources are lacking, and how this relates to outcomes, can improve how support is targeted. Second, school-level data is often collected but under-used, because cleaning and analysis need specialist skills; a guided workflow lowers that barrier. Third, it builds in practices that ad-hoc analysis often skips: data-quality auditing, leakage-safe validation, explicit thresholds and the communication of uncertainty.

The project is also a suitable final-year Computer Science project. It integrates Software Engineering (a full SDLC with a requirements specification, layered architecture, traceability and testing) with Data Science (data quality, exploratory analysis, regression, classification and evaluation following CRISP-DM-style phases; Chapman et al., 2000). It uses mature, free and well-documented technology, Linear and Logistic Regression are computationally light, and the approved synthetic dataset removes dependence on restricted data. The scope is bounded by explicit in-scope and out-of-scope lists and by MoSCoW priorities, so it can be completed by one student within an academic year.

## Significance of the Study

Table: Expected contribution to stakeholders

| Stakeholder | Contribution |
|---|---|
| Education planning officers and analysts | Faster, repeatable data-quality assessment and cleaning with an audit trail; disparity dashboards; a ranked list of schools for further review, with risk probabilities and contributing indicators |
| School administrators | Comparison against similar schools; visibility of resource gaps |
| Researchers | A reproducible analytical pipeline and an openly documented synthetic benchmark dataset with ground truth for cleaning |
| Students and educators in data science | A teaching example of a realistic, messy dataset with a known clean version |
| The student, supervisor and examiners | A demonstrable, end-to-end, tested software product with traceability from objectives to evidence |

The variables analysed map onto SDG 4 monitoring dimensions: equity across groups (Target 4.5), education facilities (4.a.1) and qualified teachers (4.c.1) (UNESCO, 2016). The project supports the *process* of evidence-based planning towards these targets. It does not measure national progress, because its demonstration data is synthetic.

## Scope of the Study

The project covers school-level (aggregate) data only: one record represents one school in one academic year. Within that boundary the system will provide:

- CSV upload, schema validation, data-quality profiling, interactive and logged cleaning, and dataset versioning;
- descriptive statistics, visual EDA, correlation analysis, and group and geographic comparisons;
- feature engineering of documented resource indicators;
- Linear Regression and Logistic Regression with group-aware or temporal validation, baselines and standard metrics;
- single-school and batch prediction, risk classification with probabilities, and school comparison;
- PDF and CSV reports on data quality, models and comparisons;
- role-based access for three roles (Analyst, Viewer and Administrator) and an audit log; and
- the synthetic dataset with its documentation, generator and validator.

The following are **out of scope**: individual learner records or any personally identifiable learner data; automatic allocation of funds, teachers or materials, and official school rankings; causal inference claims (for example, "adding a teacher raises scores by X"); advanced machine-learning models (tree ensembles, neural networks) beyond optional comparison baselines; integration with live government information systems, or acquisition of real national data during this phase; and mobile native applications, multi-tenancy and production-scale high availability.

## Limitations and Delimitations

**Limitations** (constraints outside the student's control):

- **Synthetic data.** The dataset is plausible but not calibrated to official Kenyan statistics. Results describe the generated data and the method, not real schools, and findings cannot be generalised to Kenya.
- **Observational design.** Even with real data, school-level resource data cannot support causal claims: unobserved factors such as intake, leadership and community context, reverse causation and selection all stand in the way (Shmueli, 2010). The synthetic generator deliberately includes a hidden school-quality factor to mirror this.
- **A single performance measure.** Mean examination scores capture only part of school quality, are affected by intake that schools do not control, and hide variation within schools.
- **Relative underperformance.** The approved definition flags about a quarter of each cohort whatever the absolute level, so it supports screening for review but does not identify schools below an absolute standard.
- **Resources.** One developer, one academic year part-time, a student budget and a standard laptop.

**Delimitations** (boundaries chosen by the project): school-level rather than learner-level data; Linear and Logistic Regression as the deployable models, for their interpretability; a decision-support role rather than automatic allocation; the 2015–2024 period and the 47-county geography of the synthetic dataset; and the out-of-scope items listed in the previous section.

# Literature Review

## Introduction

This chapter reviews the literature that frames the project. The review is organised around the themes of the approved literature framework. The sources cited here have been verified at the bibliographic and abstract level; the full-text reading and the structured search for the remaining themes (Kenyan official statistics, EMIS practice, early-warning systems, learning-analytics dashboards and comparable systems) are part of Phase A and will be completed for the final report. No claim that depends on a source not yet found is made here.

## School Resources and Educational Achievement

The relationship between school inputs and learning outcomes has been studied for decades, beginning with large-scale studies of educational opportunity and school effects such as Coleman et al. (1966). Reviews of production-function studies report inconsistent associations between many resource measures and achievement (Hanushek, 1997, 2003), whereas meta-analytic re-examinations of similar evidence find positive associations for some inputs (Hedges, Laine & Greenwald, 1994). In developing countries, a review of studies published between 1990 and 2010 found that most measured school and teacher characteristics had statistically insignificant effects in the higher-quality studies; the exceptions included desk availability, teachers' subject knowledge and teacher absence (Glewwe et al., 2013).

Kenyan experimental evidence shows that resource effects can be heterogeneous. Providing textbooks did not raise average test scores, and gains were concentrated among pupils who were already high-achieving (Glewwe, Kremer & Moulin, 2009). In another experiment, hiring contract teachers reduced grade-one class sizes, but pupils who stayed with civil-service teachers gained little while pupils taught by the locally hired contract teachers gained, and a governance intervention reduced the civil-service teachers' counter-responses (Duflo, Dupas & Kremer, 2015). Together these findings suggest that a useful tool should make associations visible and comparable in context while discouraging simplistic causal readings.

## Resource Disparities and SDG 4

SDG 4 commits countries to inclusive and equitable quality education and sets targets on equity (Target 4.5), education facilities (4.a) and qualified teachers (4.c) (United Nations, 2015; UNESCO, 2016). Its indicators define the dimensions along which school resources are monitored: basic services such as electricity, internet, computers, water and sanitation (4.a.1), and teachers with the minimum required training (4.c.1) (UNESCO Institute for Statistics, n.d.-a, n.d.-b). These dimensions guide the choice of resource indicators in this project. Specific magnitudes of disparities between Kenyan counties, locations or school types must be taken from official statistics; they are not stated here, and the project's synthetic data must not be used as evidence for them.

## Data Quality in Educational Data

Data quality is multi-dimensional, covering accuracy, completeness, consistency, timeliness and interpretability, and it determines whether data is fit for use (Wang & Strong, 1996). Missing data can bias analyses unless its mechanism, whether missing completely at random, at random or not at random, is considered (Rubin, 1976; Little & Rubin, 2019). Typical problems in administrative school datasets include inconsistent category labels, duplicated submissions, totals that do not equal their parts, unit errors in financial fields and stale derived ratios. Analyses that do not detect such problems can reach distorted conclusions, which motivates the validation and cleaning stages of the proposed system.

## Educational Data Mining and Predictive Analytics

Educational data mining applies prediction, clustering, relationship mining and related methods to educational data (Baker & Yacef, 2009; Romero & Ventura, 2010, 2020). Predictive analytics in education raises particular methodological risks. Explanatory and predictive modelling have different goals and need different designs, so predictive accuracy should not be read as causal explanation (Shmueli, 2010). Leakage, in which information that would not be available at prediction time enters training, inflates performance estimates (Kaufman et al., 2012). In data with dependence structures, such as the same school observed across years, random splitting lets information about a unit pass between training and test sets, and blocked or grouped cross-validation is recommended (Roberts et al., 2017).

## Regression Methods for Prediction and Risk Classification

Linear Regression gives interpretable estimates of how a predicted outcome changes with each predictor when the others are held constant, and its assumptions, diagnostics and limits are well established (James et al., 2021; Hastie, Tibshirani & Friedman, 2009). Logistic Regression models the probability of a binary outcome through the log-odds and is the standard interpretable method for binary risk classification (Hosmer, Lemeshow & Sturdivant, 2013). When the positive class is a minority, precision–recall analysis is more informative than ROC analysis alone (Saito & Rehmsmeier, 2015). Both methods are simple, well understood and explainable, which suits an accountability-sensitive public-sector context.

## Exploratory Analysis and Feature Engineering

Exploratory data analysis uses distributions, robust summaries and visualisation to understand data before modelling (Tukey, 1977), and a consistent tidy structure, with one observation per row and one variable per column, simplifies analysis (Wickham, 2014). Feature engineering builds informative predictors such as ratios and composite indices; its design must respect the timing of information to avoid leakage (Kuhn & Johnson, 2019; Kaufman et al., 2012).

## Decision-Support Systems

Decision-support systems help people make decisions by combining data, models and an interface, while the decision itself stays with the user (Power, 2002). This human-in-the-loop role is central to the proposed system: it produces flags, probabilities, comparisons and explanations for review, not decisions.

## Ethics of Educational Analytics

Learning analytics raises ethical issues, including privacy, consent and transparency in how data about learners is used (Slade & Prinsloo, 2013). Predictive models used in education can perform differently for different groups (Baker & Hawn, 2022). Automated allocation driven by past performance could also entrench disadvantage, for example if low scores led to reduced support. In Kenya, the processing of personal data is governed by the Data Protection Act, 2019 (Republic of Kenya, 2019). The proposed system avoids personal data altogether by working with school-level aggregates.

## Synthetic Data

Synthetic data can support development, testing and teaching when real data is unavailable or restricted, but its usefulness depends on its fidelity to the real phenomenon, and it is not automatically private (Jordon et al., 2022). A synthetic dataset with a known clean version has a further advantage for this project: the accuracy of cleaning can be measured against ground truth.

## Research Gap

The reviewed literature supports three gaps:

- **G1.** Resource–achievement relationships are context-dependent and mixed, so generic allocation rules are weakly supported, and context-specific, transparent analysis is needed (Hanushek, 1997, 2003; Hedges et al., 1994; Glewwe et al., 2013). The project responds with a tool for context-specific, reproducible analysis rather than fixed rules.
- **G2.** Predictive models in education risk invalid evaluation and over-interpretation through confusion of explanation and prediction, and through leakage (Shmueli, 2010; Kaufman et al., 2012; Roberts et al., 2017). The project builds group and temporal validation and leakage controls into the system.
- **G3.** The ethical and bias risks of educational prediction need explicit mitigation (Slade & Prinsloo, 2013; Baker & Hawn, 2022). The project responds with a decision-support framing, subgroup error analysis and human oversight.

Five further **candidate gaps** will be confirmed or refuted by the structured literature search before the final report: (C1) few integrated, open tools combine data-quality auditing, EDA, interpretable regression and classification, and reporting for school-level resource data in one guided workflow; (C2) limited published work applies Logistic Regression risk classification at the school level in Kenyan or East African contexts; (C3) school-level educational data mining studies rarely report data-quality handling and its effect on model reliability quantitatively; (C4) openly documented education benchmark datasets with ground truth for cleaning are scarce; and (C5) guidance on communicating uncertainty in education decision-support interfaces is limited. The contribution is primarily **design and engineering**, an artefact plus a method in the spirit of design-science research, with a methodological demonstration on synthetic data. It is not a new empirical finding about Kenyan schools.

## Conceptual Framework

Figure 2.1 shows the conceptual framework. School resources (teaching resources, learning materials, infrastructure and finance) are the independent variables; context variables (geography, ownership, education level and school size) are controls; the analytical process and the two models link them to the dependent variables (mean examination score and underperformance status); and the outputs support human decisions. All relationships in the framework are associations, not causal effects.

::figure conceptual_framework

# Research Methodology

## Research Approach and Design

The research takes a **pragmatic** stance: it is judged by whether it produces a useful, valid artefact and trustworthy analyses. The primary strategy is **design-science research**, in which the contribution is an artefact, the decision-support system, together with a documented method, evaluated against stated objectives (Hevner et al., 2004). The process follows the six activities of the design-science research methodology of Peffers et al. (2007), mapped to the project's SDLC phases in Table 3.1. The analytical strategy is **quantitative and experimental**, following the phases of CRISP-DM: data understanding, data preparation, modelling and evaluation (Chapman et al., 2000).

Table: Design-science research activities mapped to the project

| DSR activity (Peffers et al., 2007) | Project phase | Main evidence |
|---|---|---|
| 1. Identify the problem and motivate | Initiation, research | Project initiation document, problem analysis, research gap analysis |
| 2. Define the objectives of a solution | Research, requirements | Research questions and objectives, SRS (MoSCoW), traceability matrix |
| 3. Design and development | Design (pre-development), Phases D–G | Architecture, database and API design, the implemented system |
| 4. Demonstration | Phase C notebooks; system demonstration | Notebooks 01–08; end-to-end test scenario |
| 5. Evaluation | Phases C and H | Cleaning accuracy, model metrics under group and temporal validation, tests, usability |
| 6. Communication | Phase J | Final report and defence |

## Unit of Analysis and Data

The unit of analysis is one school in one academic year (a school-year record), identified by `school_id` and `academic_year`. The dataset is a synthetic census of 11,081 schools in all 47 Kenyan counties for 2015–2024; there is no sampling, and results describe the generated population and the method, not real schools. The dependent variables are `mean_exam_score` for regression and `underperformance_status` for classification. A school-year is labelled as underperforming (1) when its mean examination score is below the 25th percentile of its academic-year × education-level cohort, the definition approved by the supervisor.

## Methods for Each Research Question

Table: Methods and measures for each research question

| RQ | Method | Measures |
|---|---|---|
| RQ1 Resource disparities | Descriptive statistics by group; disparity metrics; non-parametric group tests | Medians and IQRs, P90/P10, coefficient of variation, Gini (funding), Kruskal–Wallis / Mann–Whitney with effect sizes, bootstrap confidence intervals |
| RQ2 Resource–performance associations | Spearman/Pearson correlation with confidence intervals; multiple Linear Regression with standardised inputs and cluster-robust standard errors by school | Coefficients with 95% confidence intervals, VIF |
| RQ3 Score prediction | Linear Regression; group split by school (primary) and temporal split (secondary) | MAE, RMSE and R² against the mean baseline; residual diagnostics |
| RQ4 Risk classification | Logistic Regression with class weighting and a threshold chosen on validation data | Precision, recall, F1, accuracy, ROC-AUC, PR-AUC, confusion matrix against the prior/majority baseline; calibration |
| RQ5 Effect of data quality | Cleaning scored against the reference dataset; the same model trained on minimally parsed raw, cleaned and reference data | Detection and correction rate per issue type; change in model metrics |
| RQ6 Usability of the system | Acceptance testing; task-based usability sessions (subject to ethics approval) | Requirements coverage, test pass rate, task completion, SUS |

## Correlation, Prediction and Causation

The project makes three kinds of statement and keeps them apart (Shmueli, 2010). **Associations** ("in the synthetic data, schools with higher pupil–teacher ratios have lower mean scores") are supported for the synthetic data. **Predictions** ("for schools not seen in training, the model predicts mean scores with a given MAE") are supported under group-aware validation. **Causal effects** ("reducing the pupil–teacher ratio by five would raise scores by X points") are **not** supported: the data is observational in design and synthetic, and unobserved factors, reverse causation and selection rule out causal readings. Regression coefficients will therefore be described as conditional associations, feature importance will not be described as "impact", and a risk flag will mean "flagged for human review", not "failing".

## Validity and Reliability

Internal validity is protected by leakage rules (no identifiers or target-derived features, school-grouped and temporal validation, preprocessing fitted inside the training folds), by baselines and by confidence intervals. Reliability is protected by fixed random seeds, versioned datasets, logged cleaning operations and recorded library versions, so that every result can be reproduced. External validity is limited by the synthetic data, which is stated wherever results are reported.

# Proposed System

## System Overview

SPRAAS is a guided analytics workbench. Each dataset moves through a pipeline of stages, and every stage produces persisted, versioned artefacts (dataset versions, validation runs, cleaning logs, feature sets, models, prediction runs and reports) that later stages consume. The pipeline is:

**Upload → Validate → Clean → Explore (EDA) → Engineer features → Train models → Evaluate → Predict scores → Classify risk → Compare schools → Report**

The workflow is iterative: problems found during EDA or modelling send the analyst back to cleaning or feature engineering, and earlier artefacts are never overwritten. Outputs are framed as **evidence for human decision-makers**: the system never automatically allocates funding or teachers and never produces official rankings.

## Users

Three roles are defined. The **Analyst** (planning officer or data analyst) uploads and prepares data, trains and evaluates models and produces reports. The **Viewer** (decision-maker or school stakeholder) reads dashboards, comparisons, predictions and reports for datasets shared with them. The **Administrator** manages users, roles, settings and the audit log, and is not an analytical super-user.

## Architecture

The system is designed as a modular monolith with a layered back end (Figure 4.1). A Next.js/React front end calls a versioned REST API built with FastAPI. The back end is organised into an API layer, a service layer with one module per domain, a framework-independent analytics core (pure Python functions using pandas and scikit-learn, with no database or web code) and an infrastructure layer. PostgreSQL stores metadata, lineage, logs, model metrics, prediction results, users and the audit log, while dataset contents are stored as Parquet files, one per version. The same analytics-core functions run in the Phase C research notebooks and in the API, which avoids drift between research and production code. The design specifies 17 database tables and 70 API endpoints; it has not yet been implemented.

::figure system_architecture | System architecture: layered modular monolith with a Next.js front end, FastAPI back end, framework-independent analytics core, PostgreSQL and file storage

## Functional Requirements Summary

The approved Software Requirements Specification (version 1.1) contains 111 functional requirements (75 Must, 31 Should and 5 Could) in twelve modules and 23 non-functional requirements covering performance, scalability, usability, reliability, security, privacy, maintainability, accessibility (WCAG 2.1 AA; W3C, 2018), data integrity, explainability, auditability, reproducibility, compatibility and availability. Thirteen use cases describe the main interactions. Every Must and Should requirement is traced to an objective and to at least one of 89 test cases.

Table: Functional modules of the system

| Module | Purpose |
|---|---|
| Dataset management (DM) | Upload CSV files, store immutable versions, metadata and lineage |
| Data validation (DV) | Schema, type, range, duplicate, category, logical-consistency and derived-value checks with quality scores |
| Data cleaning (DC) | Parameterised, previewed and logged cleaning operations that create new versions |
| Exploratory data analysis (EDA) | Descriptive statistics, distributions, correlations, group and geographic comparisons, disparity metrics |
| Feature engineering (FE) | Documented resource indicators in a feature registry with leakage flags |
| Model training (MT) | Linear and Logistic Regression with grouped or temporal validation, baselines and metrics |
| Performance prediction (PR) | Single-school and batch prediction of mean scores with limitations shown |
| Underperformance classification (CL) | Risk probabilities, adjustable thresholds and "flagged for review" labels |
| School comparison (CP) | Side-by-side comparison of schools and peer groups |
| Reporting (RP) | PDF and CSV reports with dataset version, model version and the synthetic-data declaration |
| Dashboard (DB) | Overview of the active dataset, disparities and models |
| Users and administration (UA) | Authentication, role-based access, sharing and the audit log |

# Data Collection and Dataset Preparation

## Why Synthetic Data

Real school-level microdata is not assumed to be available to the project, and any real data would require permissions and ethics clearance. The supervisor therefore approved the use of a **synthetic dataset** for development, experimentation and demonstration. No data is collected from schools, learners or teachers. The dataset uses Kenyan county geography with generated values: it is plausible, but it is **not** calibrated to official Kenyan statistics and must not be presented as describing real schools.

## Dataset Design

The dataset is generated by a documented, seeded Python generator. A clean **reference** dataset and a **raw** dataset with deliberately injected data-quality problems are produced together, with a log of every injected problem, so that cleaning accuracy can be scored against ground truth.

Table: Synthetic dataset summary

| Item | Value |
|---|---|
| Record granularity | One school in one academic year |
| Schools and geography | 11,081 schools in the 47 Kenyan counties |
| Years | 2015–2024 |
| Reference dataset | 100,000 rows × 61 columns (clean) |
| Raw dataset | 101,000 rows × 61 columns (including 800 exact and 200 conflicting duplicates) |
| Injected data-quality problems | 114,740 cells or rows across 32 issue types, each logged |
| Variable groups | Identification, geography, enrollment, teaching resources, infrastructure, learning materials, finance, derived indicators, academic performance, classification target |
| Reproducibility | Fixed seed (20251203); regenerated byte-for-byte; validator 43/43 checks pass on the reference file; independent integrity check 31/31 |

The generator draws static school attributes, simulates an annual panel of resources and enrollment, computes derived indicators with exact formulas, and generates the examination score from the resources, the context and a **latent school-quality factor that is not exported**, so that, as in real data, observed resources explain only part of the variation. The underperformance label is then derived from the score using the approved cohort-quartile definition. Figure 5.1 shows the generation pipeline.

::figure dataset_generation_pipeline

## Data Preparation

Data preparation will follow the data science methodology: the raw file is first inspected as text and compared with the schema; types, missing values, duplicates and the panel structure are profiled; and cleaning operations (standardising categories, resolving duplicates by keeping the copy consistent with its component totals, correcting units, handling impossible values and recomputing derived indicators) are applied one at a time, previewed and logged. Outliers are reviewed, never deleted automatically. The reference file and the injection log are used **only** to score the cleaning for RQ5 and are never used to train or tune models.

# Data Analysis and Machine Learning Techniques

## Analytical Workflow

The analysis will be carried out in eight Jupyter notebooks during Phase C, following the workflow in Figure 6.1: data understanding, cleaning, exploratory data analysis, feature engineering, Linear Regression, Logistic Regression, evaluation and interpretation. The tested functions developed in the notebooks become the analytics core of the system.

::figure data_science_workflow

## Exploratory Data Analysis

EDA will describe the distribution of each resource indicator overall and by county, region, urban or rural location, ownership and education level, using robust summaries (medians and interquartile ranges), disparity ratios such as P90/P10, the coefficient of variation and a Gini coefficient for funding. Group differences will be tested with non-parametric tests and reported with effect sizes. Associations with mean examination score will be estimated with Spearman and Pearson correlations and confidence intervals.

## Feature Engineering

Core features are documented resource indicators: pupil–teacher ratio, textbook-to-pupil ratio, pupils per classroom, funding per pupil (with a log transform), trained-teacher ratio, a weighted infrastructure score and a resource availability score, with context variables such as ownership, location, education level and region as controls. Every feature is registered with its formula, inputs and timing. Identifiers and any column derived from the target are excluded, and lagged performance is used only for forecasting the future years of known schools.

## Linear Regression for Performance Prediction

Linear Regression will model `mean_exam_score` from the resource features and controls. Two prediction questions are distinguished: **unseen schools**, evaluated with five-fold cross-validation grouped by school (GroupKFold), and **future years of known schools**, evaluated with a temporal split. Preprocessing (imputation, scaling and encoding) is fitted inside the training folds. The model will be compared with a mean baseline using MAE, RMSE and R², and checked with residual diagnostics. Coefficients will be reported with 95% confidence intervals and variance inflation factors, and interpreted as conditional associations.

## Logistic Regression for Underperformance Classification

Logistic Regression will estimate each school's probability of being in the bottom quartile of its cohort. Because the positive class is about a quarter of the data, class weighting will be considered and the decision threshold will be chosen on validation folds to reach a recall of at least 0.80, so that fewer at-risk schools are missed. The model will be compared with a majority/prior baseline using precision, recall, F1, accuracy, ROC-AUC, PR-AUC and the confusion matrix, with calibration checked (Saito & Rehmsmeier, 2015; Hosmer, Lemeshow & Sturdivant, 2013).

## Evaluation and Interpretation

Evaluation will include baselines, grouped and temporal validation, confidence intervals, a subgroup analysis of errors by region, location, ownership and level, a leakage audit before any result is reported, and a deliberate demonstration of how random row-level splitting inflates performance (Roberts et al., 2017; Kaufman et al., 2012). Only the two regression models are deployable in the system; other models may appear only as comparison baselines.

> **Preliminary synthetic-data check.** A verification run of the dataset validator on the clean reference file, with five-fold GroupKFold by school, gave R² ≈ 0.64 for Linear Regression and ROC-AUC ≈ 0.89 for Logistic Regression. These figures confirm that the dataset is learnable without leakage. They are **not research findings**: the generator's noise was set so that resources explain only part of the variance, the models were fitted on the reference rather than the cleaned raw file, and the approved threshold policy and confidence intervals were not applied. Phase C must reproduce the analysis with the full protocol before any figure is reported.

# Expected Outcomes

The project is expected to deliver:

1. **A tested web-based decision-support system** implementing all Must requirements of the SRS, with dataset versioning, validation, cleaning, EDA, feature engineering, Linear and Logistic Regression, prediction, risk classification, school comparison, reporting and role-based access.
2. **Reproducible analysis notebooks** (01–08) answering RQ1–RQ5 on the synthetic data, with the leakage audit, baselines and confidence intervals.
3. **A measured account of data-quality effects** (RQ5): detection and correction rates per issue type against the reference dataset, and the change in model metrics between raw, cleaned and reference data.
4. **A documented synthetic benchmark dataset** with its generator, validator, data dictionary and quality report.
5. **Evaluation evidence for the system** (RQ6): requirements coverage, test results and, subject to ethics approval, usability results.
6. **A final report and defence** that keep association, prediction and causation apart and state the limits of synthetic data.

The outcomes will **not** include automatic allocation decisions, school rankings, causal effect estimates or claims about the condition of real Kenyan schools. Model performance figures will be reported only after Phase C has produced them; none is promised in advance.

# Implementation Plan and Work Plan

## Implementation Phases

Table: Implementation phases

| Phase | Focus | Main activities |
|---|---|---|
| A | Academic research and documentation | Proposal, structured literature search, full-text reading, Chapter 2 draft |
| B | Dataset preparation | Synthetic dataset generated, validated and documented (completed); optional real-data decision |
| C | Data science research (Jupyter) | Data understanding, cleaning, EDA, features, Linear and Logistic Regression, evaluation, findings |
| D | Back-end development (FastAPI) | Setup, authentication, dataset, validation, cleaning, EDA, feature, training, prediction, comparison and reporting services |
| E | Database development (PostgreSQL) | Schema, migrations, constraints, indexes and the immutability trigger |
| F | Front-end development (Next.js) | Application shell, dashboard and the pages of each workflow stage |
| G | Integration | End-to-end pipeline on the synthetic raw data |
| H | Testing | Unit, integration, system, performance, security, accessibility and (after ethics approval) usability tests |
| I | Deployment | Demonstration deployment with a local container fallback |
| J | Documentation and defence | Final report, user manual, presentation and defence preparation |

Application development (Phases D–G) starts only after Phase C has produced the tested analytics-core functions and the Python 3.12/3.13 environment has been repaired.

## Work Plan and Timeline

The plan covers an estimated 32 weeks of part-time work (about 15–20 hours a week), including a three-week buffer. Weeks are relative to the project start, because the plan has not yet been mapped to the university calendar. The critical path runs from the approved proposal through data science research, the machine-learning and reporting services, integration and testing to the final report.

::figure project_gantt_chart

::include pre_development/03_feasibility/PROJECT_TIMELINE.md sections=2 level=3

## Resource Requirements and Budget

The project uses free and open-source software (Python, pandas, scikit-learn, FastAPI, PostgreSQL, Node.js and Next.js, Git) on the student's existing laptop, with free hosting tiers for the demonstration. The estimates below are in Kenya shillings (December 2026) and must be re-checked before any purchase.

Table: Estimated budget (KES)

| Item | One-off (KES) | Recurring (KES) | Notes |
|---|---|---|---|
| Development hardware (existing laptop) | 0 | — | Assumed available |
| Software (open source) | 0 | 0 | Python, Node.js, VS Code, PostgreSQL, Git |
| Hosting (free tiers) | 0 | 0–1,000 per month | An entry back-end tier is roughly USD 5–7 per month (estimate) |
| Domain name (optional) | — | ≈ 1,500–2,500 per year | A free platform subdomain can be used instead |
| Internet | — | ≈ 1,000–3,000 per month | Student's existing connection |
| Printing and binding of the report | ≈ 1,500–3,000 | — | Depends on university requirements |
| **Total (minimum)** | **≈ 1,500–3,000** | **≈ 1,000–3,000 per month** | Free tiers, no domain |

# Ethical Considerations

The project processes only **synthetic, school-level aggregate data**. No real school, learner or teacher data is collected, and the system rejects or warns about uploaded columns that resemble learner personal data (NFR-PRIV-01). Every dataset is labelled as synthetic, and reports carry a synthetic-data declaration. Although no personal data is processed, the design follows the principles of the Data Protection Act, 2019 (Republic of Kenya, 2019) in case real data is used later: data minimisation, purpose limitation, access control, retention limits and an audit trail. Security controls are based on the OWASP Top 10:2025 categories.

The system is a decision-support tool. Its outputs are advisory, are shown with their uncertainty and limitations, and must be reviewed by people who are accountable for decisions. Subgroup error analysis will check whether the models perform differently for different groups of schools (Baker & Hawn, 2022).

**Research with human participants.** The usability sessions planned for Phase H involve human participants. They **require the institutional ethics procedure and approvals of Egerton University** before any participant is recruited or any data is collected from participants. That procedure has not yet been obtained (open item E1), so the usability sessions are blocked until it has been followed. Usability sessions will require informed consent and anonymised notes. If real school data is ever pursued, data-access permissions and ethics clearance will be obtained first.

# References {-}

::references

::appendices

# Requirement Counts by Module

::include pre_development/04_requirements/SRS.md sections=7 level=2

# Objectives–Research Questions Alignment

Table: Alignment of research questions with specific objectives (● primary link, ○ secondary link)

| | SO1 | SO2 | SO3 | SO4 | SO5 | SO6 |
|---|---|---|---|---|---|---|
| RQ1 | ● | | ● | | | |
| RQ2 | ● | | ● | ● | | |
| RQ3 | ● | | | ● | | |
| RQ4 | ● | | | | ● | |
| RQ5 | ● | ● | | ○ | ○ | |
| RQ6 | | | | | | ● |

# Success Criteria

::include pre_development/01_project_initiation/PROJECT_INITIATION_DOCUMENT.md sections=13 level=2

# Items Requiring Supervisor or University Confirmation

Table: Open items to be confirmed before submission

| Item | Status | Action |
|---|---|---|
| Declaration and approval pages | Completed with the confirmed student and supervisor details; signatures and dates left for completion by hand | Sign and date the printed copy; adjust the wording if the department prescribes its own |
| Egerton University formatting and proposal guidelines | Not yet obtained | This document uses proposed defaults (Times New Roman 12 pt, 1.5 spacing, 1-inch margins, APA 7); adjust to the official guidelines |
| Ethics procedure for usability sessions (E1) | Not yet obtained | Obtain from the department or the university's research office before Phase H |
| Mapping of relative weeks to the academic calendar | Pending | Map once submission and defence dates are known |
| SUS instrument and its benchmark of 68 | Source still to be found | Cite a verified source before the usability criterion is reported |
| Coleman et al. (1966) co-author list; Harris et al. (2020) author order | Open bibliographic points | Confirm against the original records |
