---
doc_type: Research Methodology
out: 03_research_methodology/Research_Methodology
version: Document 3 of the academic submission package · Sources: pre_development/02_research, pre_development/07_data_science, dataset/documentation
---

# Document Information

This document sets out how the research for the School-Level Performance and Resource Allocation Analytics System (SPRAAS) will be conducted. It covers the research approach and design, the design and generation of the synthetic dataset, and the data science workflow: data understanding, cleaning, exploratory data analysis, feature engineering, Linear Regression, Logistic Regression, validation, evaluation metrics and interpretation. It ends with the ethical considerations and limitations. The content is taken from the approved pre-development documentation, which remains the authoritative source.

> **Data notice.** All analysis uses a **synthetic** dataset of 100,000 school-year records (11,081 schools, 47 counties, 2015–2024). The data are plausible but not calibrated to official Kenyan statistics. Findings describe the synthetic data and the method; they are not evidence about real Kenyan schools. The models identify associations useful for prediction; they do not establish causal effects.

> The figures quoted as **preliminary synthetic-data results** (R² ≈ 0.64 for Linear Regression and ROC-AUC ≈ 0.89 for Logistic Regression) come from a verification run of the dataset validator. They are not the project's research findings, which will be produced in the notebooks of Phase C.

> References in the form "FILE.md §n" point to the project's repository documents.

::toc
::lot
::lof
::body

# Research Approach and Design

::include pre_development/02_research/RESEARCH_METHODOLOGY.md sections=1-7

# Conceptual Framework

::include pre_development/02_research/CONCEPTUAL_FRAMEWORK.md

# Dataset Design and Generation

::include dataset/documentation/DATASET_GENERATION_REPORT.md sections=1-5,7

# Data Science Workflow

::include pre_development/07_data_science/DATA_SCIENCE_METHODOLOGY.md

# Feature Engineering

::include pre_development/07_data_science/FEATURE_ENGINEERING_PLAN.md

# Data Preparation, Validation Strategy and Leakage Control

::include pre_development/07_data_science/ML_DATA_PREPARATION_PLAN.md

# Modelling Plan

::include pre_development/07_data_science/MODELING_PLAN.md

# Evaluation Metrics and Interpretation

::include pre_development/07_data_science/MODEL_EVALUATION_PLAN.md

# Ethical Considerations and Limitations

::include pre_development/02_research/RESEARCH_METHODOLOGY.md sections=8,9

# References {-}

::references
