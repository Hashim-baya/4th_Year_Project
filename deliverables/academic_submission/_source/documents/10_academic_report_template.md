---
doc_type: Final Year Project Report
out: 10_academic_report_template/Academic_Report_Template
chapter_label: yes
statement: A project report submitted to the Department of Computer Science, Faculty of Science, Egerton University, in partial fulfilment of the requirements for the award of the degree of BSc Computer Science
version: Report template · Sections highlighted in [square brackets] are to be written after the data science experiments and the system implementation have been completed. No result in this template has been produced yet.
---

# Declaration

I, **Hashim Baya Nassoro**, Registration Number **S13/02928/23**, hereby declare that this project, titled **School-Level Performance and Resource Allocation Analytics System**, is my original academic work and has been prepared in partial fulfilment of the academic requirements of the Department of Computer Science, Faculty of Science.

I confirm that this work has not been submitted to any other institution for the award of a degree, diploma or other academic qualification. All sources of information used in preparing this work have been appropriately acknowledged and referenced.

I understand that plagiarism, fabrication of research findings and misrepresentation of information constitute academic misconduct.

**Student Name:** Hashim Baya Nassoro

**Registration Number:** S13/02928/23

Signature: ______________________________ Date: ____________________

# Supervisor's Approval

This project report is submitted for academic review under the supervision of Dr. Bosire, Department of Computer Science, Faculty of Science.

**Supervisor:** Dr. Bosire

Signature: ______________________________ Date: ____________________

# Acknowledgements

I thank my supervisor, Dr. Bosire, for guidance throughout this project, and the Department of Computer Science, Faculty of Science, Egerton University. [[Add any further acknowledgements at the end of the project.]]

# Abstract

[[To be written after the results are available (250–350 words, or the limit set by the department): the problem; the general objective; the methods (design-science research, CRISP-DM, the synthetic dataset, Linear and Logistic Regression, grouped and temporal validation); the key results from Chapter 5; the contribution; and the statement that the data is synthetic, so the results demonstrate the method and the system rather than findings about real Kenyan schools.]]

**Keywords:** educational data mining; decision-support system; resource allocation; Linear Regression; Logistic Regression; data quality; synthetic data; SDG 4

::toc
::lof
::lot

# List of Abbreviations

| Abbreviation | Meaning |
|---|---|
| API | Application Programming Interface |
| CRISP-DM | Cross-Industry Standard Process for Data Mining |
| DSR | Design-Science Research |
| EDA | Exploratory Data Analysis |
| LR / LogR | Linear Regression / Logistic Regression |
| PR-AUC / ROC-AUC | Area under the Precision–Recall / Receiver Operating Characteristic curve |
| PTR / TPR | Pupil–Teacher Ratio / Textbook-to-Pupil Ratio |
| RBAC | Role-Based Access Control |
| SDG | Sustainable Development Goal |
| SPRAAS | School-Level Performance and Resource Allocation Analytics System |
| SRS | Software Requirements Specification |
| [[add others as used]] | |

> **How to use this template.** The structure follows the proposed report structure in FINAL_REPORT_STRUCTURE.md, re-arranged into six chapters: the proposed Chapter Three is split into Chapter 3 (methodology and data) and Chapter 4 (system analysis and design), and the proposed Chapter Four becomes Chapter 5. Confirm the chapter structure, word limits and formatting with the supervisor and the Egerton University guidelines before writing. Sections marked *post-implementation* must be written only from real results; **no result may be entered before it has been produced and checked**. The preliminary verification figures (R² ≈ 0.64, ROC-AUC ≈ 0.89) are **not** findings and must not be reported as results.

::body

# Introduction

## Background

[[Adapt from the Project Proposal, Section 1.1: resource allocation in education, SDG 4 and its school-level indicators, the Kenyan context, the mixed evidence on resources and outcomes, and the purpose of school-level analytics. Cite only verified sources from docs/REFERENCES.md.]]

## Statement of the Problem

[[Adapt from the Project Proposal, Section 1.2.]]

## Objectives

### General Objective

To develop and evaluate a web-based decision-support system that analyses school-level educational data to identify resource disparities, predict mean examination performance using Linear Regression, and classify schools at risk of underperformance using Logistic Regression, in support of evidence-based resource planning aligned with SDG 4.

### Specific Objectives

1. To review literature on school resources and performance, educational data mining, and regression-based prediction and risk classification, and to derive a conceptual framework (SO1).
2. To prepare a documented school-level dataset and to design and implement validation and cleaning procedures with an audit trail (SO2).
3. To analyse resource disparities and resource–performance associations through EDA and statistical testing (SO3).
4. To develop and evaluate a Linear Regression model that predicts school mean examination score (SO4).
5. To develop and evaluate a Logistic Regression model that classifies schools at risk of underperformance (SO5).
6. To design, implement and test a web-based system that integrates dataset management, validation, cleaning, EDA, feature engineering, modelling, prediction, comparison and reporting (SO6).

## Research Questions

1. How are educational resources distributed across schools, and what disparities exist by county/region, urban/rural location, ownership and education level? (RQ1)
2. Which school-level resource indicators are statistically associated with mean examination performance, and how strongly? (RQ2)
3. How accurately can Linear Regression predict school mean examination scores for (a) schools not seen in training and (b) future years of already-observed schools? (RQ3)
4. How effectively can Logistic Regression identify schools at risk of underperformance (bottom quartile of their year × level cohort)? (RQ4)
5. How do data-quality problems affect the reliability of educational analytics and model results? (RQ5)
6. How can a web-based decision-support system make this workflow accessible and usable for education stakeholders while communicating limitations? (RQ6)

## Justification

[[Adapt from the Project Proposal, Section 1.5.]]

## Significance of the Study

[[Adapt from the Project Proposal, Section 1.6.]]

## Scope

[[Adapt from the Project Proposal, Section 1.7, including the out-of-scope list.]]

## Limitations and Delimitations

[[Adapt from the Project Proposal, Section 1.8. State the synthetic-data limitation explicitly.]]

## SDG 4 Alignment

[[Summarise the SDG alignment table of the Project Initiation Document, §14.]]

## Organisation of the Report

[[One paragraph describing Chapters 2–6.]]

# Literature Review

## Introduction

[[Search method: databases, keywords, inclusion and exclusion criteria, and PRISMA-style counts from LITERATURE_SEARCH_STRATEGY.md.]]

## Educational Performance Analytics

[[Write after full-text reading.]]

## Educational Resource Disparities

[[Use official Kenyan statistics only after they have been sourced and verified. Do not use the synthetic data as evidence of real disparities.]]

## Resources and Achievement

[[Hanushek (1997, 2003); Hedges et al. (1994); Glewwe et al. (2013); Glewwe, Kremer & Moulin (2009); Duflo, Dupas & Kremer (2015). Use the corrected claims recorded in docs/REFERENCES.md §3.]]

## Data-Driven Education Planning and EMIS

[[Sources still to be found (docs/REFERENCES.md §4).]]

## Data Quality in Educational Data

[[Wang & Strong (1996); Rubin (1976); Little & Rubin (2019).]]

## Educational Data Mining and Predictive Analytics

[[Baker & Yacef (2009); Romero & Ventura (2010, 2020); Shmueli (2010); early-warning literature to be sourced.]]

## Regression for Performance Prediction

[[James et al. (2021); Hastie et al. (2009).]]

## Logistic Regression for Risk Classification

[[Hosmer, Lemeshow & Sturdivant (2013); Saito & Rehmsmeier (2015).]]

## Model Evaluation and Leakage

[[Kaufman et al. (2012); Roberts et al. (2017).]]

## Decision-Support Systems in Education

[[Power (2002); learning-analytics dashboard studies to be sourced.]]

## Ethics and Limitations of Predictive Models

[[Slade & Prinsloo (2013); Baker & Hawn (2022); Data Protection Act, 2019.]]

## Synthetic Data in Research

[[Jordon et al. (2022).]]

## Related Studies

Table: Comparison of related systems and studies

| Study / system | Context | Data level | Methods | Data-quality handling | Gap relative to this project |
|---|---|---|---|---|---|
| [[to be compiled from the literature search]] | | | | | |

## Research Gap

[[Finalise the positioning statement of RESEARCH_GAP_ANALYSIS.md §3 after the search has confirmed or refuted candidate gaps C1–C5.]]

## Conceptual Framework

[[To be written: Figure 2.x (12_supporting_materials/diagrams/conceptual_framework.png) and explain it, following CONCEPTUAL_FRAMEWORK.md.]]

## Summary

[[Summarise the chapter.]]

# Research Methodology and Data

## Research Approach and Design

[[Pragmatic paradigm; design-science research (Hevner et al., 2004; Peffers et al., 2007); CRISP-DM (Chapman et al., 2000). See Document 3, Chapter 1.]]

## Development Methodology

[[Iterative SDLC with phases A–J; see Document 7.]]

## Dataset Preparation

[[Synthetic generation, its rationale and the supervisor approval; the synthetic-data declaration. See DATASET_GENERATION_REPORT.md.]]

## Dataset Description

[[Granularity, variables and schema; summary from the data dictionary (full dictionary in an appendix).]]

## Data Quality Methodology

[[Validation checks, the 32 injected issue types, and how cleaning accuracy is scored against the reference dataset.]]

## Data Analysis Methodology

[[EDA and disparity metrics; feature engineering; Linear and Logistic Regression; grouped and temporal validation; metrics; leakage controls. See Documents 3 and 8.]]

## Ethical Considerations

[[Synthetic data; no personal data; the decision-support framing; the Egerton University ethics procedure and approvals obtained for the usability sessions (state the actual approval and its reference only once obtained).]]

# System Analysis and Design

## System Requirements

[[Summary of the 111 functional and 23 non-functional requirements; the full SRS and RTM in an appendix (Document 4).]]

## System Analysis

[[As-is and to-be analysis, use cases and workflow (Document 6, Chapters 1–2).]]

## System Architecture

[[Architecture figure and explanation (Document 6, Chapter 3).]]

## Design Diagrams

[[Context and Level 1 DFDs, UML use case, activity, sequence, component and class diagrams (Document 6). Renumber captions by chapter.]]

## Database Design

[[ERD and key constraints (Document 6, Chapter 7).]]

## User Interface Design

[[Sitemap, page specifications and wireframes; replace wireframes with screenshots in Chapter 5 once implemented.]]

# Implementation, Results and Testing

> *Post-implementation chapter.* Every section below must be written from results that have actually been produced. Leave the placeholders until then.

## Implementation Environment

[[Post-implementation: hardware, operating system, Python and library versions, front-end and database versions actually used.]]

## System Implementation

[[Post-implementation: modules, key algorithms and screenshots of the implemented system.]]

## Data Cleaning Results

[[Post-implementation (notebooks 01–02): detection and correction rates per issue type against the reference dataset.]]

Table: Data cleaning accuracy by issue category (to be completed from notebook results)

| Issue category | Injected | Detected | Corrected | Detection rate | Correction rate |
|---|---|---|---|---|---|
| [[category]] | [[n]] | [[n]] | [[n]] | [[%]] | [[%]] |

## Exploratory Data Analysis Results

[[Post-implementation (notebook 03): disparities and associations on the synthetic data, with the synthetic-data caveat.]]

## Feature Engineering

[[Post-implementation (notebook 04): the final feature set and leakage checks.]]

## Model Training and Evaluation

[[Post-implementation (notebooks 05–07): results under the full protocol, with baselines, confidence intervals, subgroup analysis and the leakage demonstration.]]

Table: Linear Regression results (to be completed)

| Validation | MAE | RMSE | R² | Mean-baseline RMSE |
|---|---|---|---|---|
| GroupKFold (unseen schools) | [[value ± CI]] | [[value ± CI]] | [[value ± CI]] | [[value]] |
| Temporal (future years) | [[value]] | [[value]] | [[value]] | [[value]] |

Table: Logistic Regression results (to be completed)

| Validation | Precision | Recall | F1 | ROC-AUC | PR-AUC | Threshold |
|---|---|---|---|---|---|---|
| GroupKFold (unseen schools) | [[value]] | [[value]] | [[value]] | [[value]] | [[value]] | [[value]] |
| Temporal (future years) | [[value]] | [[value]] | [[value]] | [[value]] | [[value]] | [[value]] |

## System Testing Results

[[Post-implementation: functional, performance, security, accessibility and usability results, traced to the test cases of Document 8.]]

Table: Test execution summary (to be completed)

| Test level | Planned | Executed | Passed | Failed | Notes |
|---|---|---|---|---|---|
| [[level]] | [[n]] | [[n]] | [[n]] | [[n]] | |

## Interpretation

[[Post-implementation (notebook 08): describe coefficients as conditional associations; do not make causal claims; state the synthetic-data limitation.]]

# Discussion, Conclusion and Recommendations

## Discussion

[[Post-implementation: compare the results with the literature; explain what the synthetic results do and do not show.]]

## Achievement of Objectives

Table: Achievement of the specific objectives (to be completed)

| Objective | Evidence | Achieved? |
|---|---|---|
| SO1 | [[evidence]] | [[yes / partly / no]] |
| SO2 | [[evidence]] | [[ ]] |
| SO3 | [[evidence]] | [[ ]] |
| SO4 | [[evidence]] | [[ ]] |
| SO5 | [[evidence]] | [[ ]] |
| SO6 | [[evidence]] | [[ ]] |

## Conclusions

[[Post-implementation.]]

## Limitations

[[Synthetic data; observational design; single performance measure; relative underperformance definition; any limitation found during the work.]]

## Recommendations

[[Post-implementation: for stakeholders and for data collection.]]

## Future Work

[[Real data subject to approval; causal designs; additional models; EMIS integration.]]

# References {-}

[[To be written: the APA 7 reference list of the works actually cited in the final report, copied from the verified entries in docs/REFERENCES.md. Include only works that are cited in the text.]]

::appendices

# Dataset Schema

[[Summary of dataset/schema/dataset_schema.json.]]

# Data Dictionary

[[See 12_supporting_materials/Dataset_Documentation_and_Data_Dictionary.]]

# Software Requirements Specification and Traceability Matrix

[[Document 4.]]

# Testing Evidence

[[Post-implementation: test case results.]]

# User Manual

[[Post-implementation.]]

# Usability Instruments

[[SUS questionnaire (cite its verified source) and the consent form approved under the Egerton University ethics procedure.]]
