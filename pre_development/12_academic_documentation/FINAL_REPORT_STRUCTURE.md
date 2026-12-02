# Proposed Final Report Structure

> **This is a proposed template.** It must be adapted to the official project guidelines of the university and department (chapter names, ordering, word limits, formatting, citation style, declaration wording). Confirm with the supervisor before writing.

Citation style: **APA 7th edition** (or as the department requires). Manage references in Zotero, and only cite sources that have been read and verified.

## Preliminary pages
1. Title page (title, student name and registration number, degree, department, university, supervisor, month/year)
2. Declaration (student originality statement)
3. Approval (supervisor signature)
4. Dedication *(optional)*
5. Acknowledgements
6. Abstract (≈ 250–350 words: problem, objectives, methods, key results, contribution, the synthetic-data note)
7. Table of contents
8. List of figures
9. List of tables
10. List of abbreviations (SDG, EDA, PTR, TPR, LR, LogR, ROC-AUC, PR-AUC, RBAC, API, SRS, …)

## Chapter One — Introduction
1.1 Background · 1.2 Problem statement · 1.3 General objective · 1.4 Specific objectives · 1.5 Research questions · 1.6 Justification · 1.7 Scope · 1.8 Limitations (**including the synthetic data**) · 1.9 Significance · 1.10 SDG 4 alignment · 1.11 Report organisation
*Sources: PID, Problem Analysis, Research Questions and Objectives.*

## Chapter Two — Literature Review
2.1 Introduction (search method, PRISMA-style counts) · 2.2 Educational performance analytics · 2.3 Educational resource disparities · 2.4 Resources and achievement evidence · 2.5 Data-driven education planning and EMIS · 2.6 Data quality in educational data · 2.7 Educational data mining and predictive analytics · 2.8 Regression for performance prediction · 2.9 Logistic Regression for risk classification · 2.10 Model evaluation and leakage · 2.11 Decision-support systems in education · 2.12 Ethics and limitations of predictive models · 2.13 Synthetic data in research · 2.14 Related studies (comparison table) · 2.15 Research gap · 2.16 Conceptual framework · 2.17 Summary
*Sources: Literature Review Framework, Research Gap Analysis, Conceptual Framework.*

## Chapter Three — Methodology and System Analysis
3.1 Research methodology (design-science or applied-research approach; CRISP-DM) · 3.2 Development methodology (iterative SDLC) · 3.3 Dataset preparation (synthetic generation, rationale, declaration) · 3.4 Dataset description (granularity, variables, schema) · 3.5 Data quality methodology (validation, injected-issue design, cleaning evaluation) · 3.6 Data analysis methodology (EDA, features, LR, LogR, splitting, metrics) · 3.7 System requirements (functional and non-functional summary; full SRS in an appendix) · 3.8 System analysis (as-is and to-be, use cases, workflow) · 3.9 System architecture · 3.10 Design diagrams (DFD, UML) · 3.11 Database design (ERD) · 3.12 Ethical considerations
*Sources: 03–09 pre-development folders, dataset documentation.*

## Chapter Four — System Implementation and Results
4.1 Implementation environment · 4.2 System implementation (modules, key algorithms, screenshots) · 4.3 Data cleaning results (accuracy against the reference) · 4.4 EDA results (disparities, relationships) · 4.5 Feature engineering · 4.6 Model training · 4.7 Model evaluation (baselines, CV, test, subgroups, leakage demonstration) · 4.8 System testing results (functional, performance, security, usability, accessibility) · 4.9 Interpretation (associational, with synthetic-data caveats)

## Chapter Five — Discussion, Conclusion and Recommendations
5.1 Discussion (results vs literature; what the synthetic results do and do not show) · 5.2 Achievement of objectives (table: SO → evidence) · 5.3 Conclusions · 5.4 Limitations · 5.5 Recommendations (for stakeholders and for data collection) · 5.6 Future work (real data, causal designs, additional models, EMIS integration)

## References
APA 7th edition; alphabetical; only works cited in the text.

## Appendices
A. Dataset schema (`dataset_schema.json` summary) · B. Data dictionary · C. Sample dataset (preview) · D. Full SRS and RTM · E. Testing evidence (test case results) · F. User manual · G. Technical documentation (API, deployment) · H. Supporting diagrams · I. Additional analysis (sensitivity analyses) · J. Project schedule and risk register · K. Usability instruments (SUS questionnaire, consent form)
