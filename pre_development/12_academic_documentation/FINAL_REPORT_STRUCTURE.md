# Proposed Final Report Structure

**Institution:** Egerton University. **Status (2026-12-03):** the project's scope, objectives, requirements, synthetic-dataset approach and underperformance definition are approved by the supervisor. **This report structure and the formatting specification in §A remain proposed** until they are checked against Egerton University's official project-report guidelines, which have not yet been obtained.

> **This is a proposed template.** It must be adapted to the official guidelines of the university and department (chapter names, ordering, word limits, formatting, citation style, declaration wording). Confirm with the supervisor before writing.

Citation style: **APA 7th edition** (or as the department requires). Manage references in Zotero, and only cite sources that have been read and verified. The verified seed list is in [docs/REFERENCES.md](../../docs/REFERENCES.md).

## A. Formatting specification (proposed defaults, pending Egerton University guidelines)

These are common academic defaults. Replace any item that the official guidelines specify differently.

| Element | Proposed default |
|---|---|
| Font | Times New Roman, 12 pt for body text |
| Headings | Chapter titles 14 pt bold, centred, upper case (e.g., "CHAPTER ONE: INTRODUCTION"); level-2 headings 12 pt bold (e.g., "1.1 Background"); level-3 headings 12 pt bold italic (e.g., "1.1.1 …"). Numbered decimally within each chapter |
| Line spacing | 1.5 for body text; single for tables, figure captions, block quotations and the reference list (with one blank line between references) |
| Paragraphs | Justified; 6 pt after each paragraph, or a first-line indent of 0.5 in; not both |
| Margins | 1 in on all sides (the default used in the academic submission package, `deliverables/academic_submission/`). If the guidelines require a binding margin, use 1.5 in on the left |
| Paper | A4, single-sided |
| Page numbers | Lower-case roman numerals (i, ii, …) on the preliminary pages, with the title page counted but not numbered; arabic numerals from 1 at Chapter One; bottom centre |
| Tables | Numbered by chapter (Table 3.1, Table 3.2, …); caption **above** the table; source line below the table where applicable |
| Figures | Numbered by chapter (Figure 3.1, …); caption **below** the figure; diagrams exported as vector or ≥ 300 dpi images; each one referred to in the text before it appears |
| Equations | Numbered by chapter on the right, e.g., (3.1) |
| Citations | APA 7th edition in the text and in the reference list (hanging indent 0.5 in) |
| Code | Short listings only, in a monospaced font (e.g., Consolas 10 pt), numbered as Listings; full code in the repository, referenced in an appendix |

**Mapping from the pre-development documents.** Figures in the Markdown documents are numbered per document ("Figure 1", "Figure 2", …). When they are moved into the report they must be renumbered by chapter and given captions in the format above.

**To obtain from Egerton University (faculty or department) before writing:**

1. The official project-report guidelines: chapter structure, word or page limits, and formatting.
2. The required wording of the declaration and approval pages.
3. The required citation style (APA 7 assumed).
4. Whether the abstract has a word limit and whether keywords are required.
5. The submission format (printed and bound copies, PDF, a similarity-check report and its threshold).
6. The ethics procedure for usability sessions with participants (see [RESEARCH_METHODOLOGY.md](../02_research/RESEARCH_METHODOLOGY.md) §8).

The title page, declaration and approval page must contain only the real details of the student, the supervisor and the dates. **No placeholder names, registration numbers, dates or signatures are to be invented.**

## B. Proposed structure

## Preliminary pages
1. Title page (title, student name and registration number, degree, department, Egerton University, supervisor, month/year; all to be filled with the real details)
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
3.1 Research methodology (pragmatic, design-science research with CRISP-DM; see [RESEARCH_METHODOLOGY.md](../02_research/RESEARCH_METHODOLOGY.md)) · 3.2 Development methodology (iterative SDLC) · 3.3 Dataset preparation (synthetic generation, rationale, declaration) · 3.4 Dataset description (granularity, variables, schema) · 3.5 Data quality methodology (validation, injected-issue design, cleaning evaluation) · 3.6 Data analysis methodology (EDA, features, LR, LogR, splitting, metrics) · 3.7 System requirements (functional and non-functional summary; full SRS in an appendix) · 3.8 System analysis (as-is and to-be, use cases, workflow) · 3.9 System architecture · 3.10 Design diagrams (DFD, UML) · 3.11 Database design (ERD) · 3.12 Ethical considerations
*Sources: RESEARCH_METHODOLOGY.md, the 03–09 pre-development folders and the dataset documentation (including the [integrity report](../../dataset/validation/dataset_integrity_report.md)).*

## Chapter Four — System Implementation and Results
4.1 Implementation environment · 4.2 System implementation (modules, key algorithms, screenshots) · 4.3 Data cleaning results (accuracy against the reference; *notebooks 01–02*) · 4.4 EDA results (disparities, relationships) · 4.5 Feature engineering · 4.6 Model training · 4.7 Model evaluation (baselines, CV, test, subgroups, leakage demonstration) · 4.8 System testing results (functional, performance, security, usability, accessibility) · 4.9 Interpretation (associational, with synthetic-data caveats; *notebook 08*). The preliminary verification results (R² ≈ 0.64, ROC-AUC ≈ 0.89) are **not** reported as findings; only the results of the full Phase C protocol are

## Chapter Five — Discussion, Conclusion and Recommendations
5.1 Discussion (results vs literature; what the synthetic results do and do not show) · 5.2 Achievement of objectives (table: SO → evidence) · 5.3 Conclusions · 5.4 Limitations · 5.5 Recommendations (for stakeholders and for data collection) · 5.6 Future work (real data, causal designs, additional models, EMIS integration)

## References
APA 7th edition; alphabetical; only works cited in the text.

## Appendices
A. Dataset schema (`dataset_schema.json` summary) · B. Data dictionary · C. Sample dataset (preview) · D. Full SRS and RTM · E. Testing evidence (test case results) · F. User manual · G. Technical documentation (API, deployment) · H. Supporting diagrams · I. Additional analysis (sensitivity analyses) · J. Project schedule and risk register · K. Usability instruments (SUS questionnaire, consent form)
