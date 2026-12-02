# Project Justification

## 1. Why the project is worth undertaking

1. **A real decision problem.** Allocating limited educational resources equitably is a recurring public-sector task. Better information about where resources are lacking, and how this relates to outcomes, can improve how support is targeted. A tool that makes this analysis reproducible and auditable has practical value.
2. **A documented gap between data and decisions.** School-level data is often collected but under-used, because cleaning and analysis need specialist skills. A guided workflow lowers that barrier.
3. **Responsible analytics.** The project builds in practices often skipped in ad-hoc analysis: data-quality auditing, leakage-safe validation, explicit thresholds, and communication of uncertainty.

## 2. Relevance to Computer Science

- Algorithms and data structures for validating and transforming tabular data at scale (100k+ rows), including vectorised operations and efficient file formats.
- Software design: layered and modular architecture, API design, persistence, and security (authentication, authorisation, upload hardening).
- Human–computer interaction: designing an analytics workflow that non-programmers can use and that communicates uncertainty accurately.

## 3. Relevance to Data Science and Machine Learning

- An end-to-end data science lifecycle that follows CRISP-DM-style phases (Chapman et al., 2000): data understanding, preparation, modelling, evaluation and deployment.
- Supervised learning for both a continuous target (Linear Regression) and a binary target (Logistic Regression), with baselines, cross-validation and appropriate metrics.
- Methodological rigour: group and temporal splitting for panel data, leakage prevention, missing-data mechanisms, and interpretability.

## 4. Relevance to Software Engineering

- A full SDLC: requirements engineering (an IEEE/ISO 29148-style SRS), analysis (use cases, DFDs), design (UML, ERD, API specification), implementation, testing (unit to acceptance), deployment and documentation.
- Traceability from objectives to requirements to tests.
- Quality attributes: reproducibility, auditability, maintainability and performance, each with measurable criteria.

## 5. Relevance to SDG 4

The system's variables map onto SDG 4 monitoring dimensions: facilities (4.a.1), qualified teachers (4.c.1) and equity across groups (4.5). The project supports the *process* of evidence-based planning towards these targets. See the SDG alignment table in the [PID](PROJECT_INITIATION_DOCUMENT.md#14-sdg-alignment).

## 6. Contribution to education stakeholders

| Stakeholder | Contribution |
|---|---|
| Education planning officers | Disparity dashboards; a ranked list of schools for further review, with risk probabilities |
| School administrators | Comparison against similar schools; resource-gap visibility |
| Researchers | A reproducible pipeline and an openly documented synthetic benchmark dataset |
| Students and educators in data science | A teaching example of a realistic, messy dataset with ground truth for cleaning |

## 7. Feasibility as a final-year project

| Dimension | Assessment |
|---|---|
| Technical | All components use mature, free, well-documented tools. Linear and Logistic Regression are computationally light. |
| Data | The supervisor-approved synthetic dataset removes dependence on restricted data for development and experimentation. Real data can be integrated later, subject to approval and ethics clearance. |
| Scope control | Clear in-scope and out-of-scope boundaries (PID §7), MoSCoW prioritisation in the SRS, and optional "Could" features. |
| Time | An estimated 32-week plan with buffer ([PROJECT_TIMELINE.md](../03_feasibility/PROJECT_TIMELINE.md)). |
| Skills | Python, data analysis, web development and databases are taught in typical CS curricula. Learning risks are listed in the risk register. |

**Conclusion.** The project is justified academically (it integrates CS, SE and DS with methodological rigour), practically (it addresses a real SDG-aligned decision problem) and logistically (it is feasible within the constraints).

## References

- Chapman, P., Clinton, J., Kerber, R., Khabaza, T., Reinartz, T., Shearer, C., & Wirth, R. (2000). *CRISP-DM 1.0: Step-by-step data mining guide*. SPSS Inc.
- ISO/IEC/IEEE. (2018). *Systems and software engineering — Life cycle processes — Requirements engineering* (ISO/IEC/IEEE Standard No. 29148:2018). International Organization for Standardization.
- United Nations General Assembly. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development* (A/RES/70/1). United Nations.

> Verified on 2026-12-03. See [REFERENCES.md](../../docs/REFERENCES.md).
