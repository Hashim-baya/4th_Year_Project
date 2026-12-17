# Academic Submission Package — Deliverables Index

**Project:** School-Level Performance and Resource Allocation Analytics System (SPRAAS), Egerton University
**Student:** Hashim Baya Nassoro · **Registration Number:** S13/02928/23
**Faculty / Department:** Faculty of Science · Department of Computer Science · **Degree:** BSc Computer Science
**Supervisor:** Dr. Bosire
**Prepared:** 2026-12-04, from the supervisor-approved pre-development documentation (branch `pre-development`); identity details added 2026-12-06
**Status:** documentation only. No application code has been written, and nothing has been deployed.

The approved documents in `pre_development/`, `dataset/documentation/` and `docs/` remain the source of truth. The documents in this package are composed from them: most chapters reuse the approved text verbatim, through the include directives in `_source/documents/`. The Project Proposal, Concept Note, Project Summary and Supervisor Review Checklist add new connecting prose written from the same sources. No requirement, objective, design element, reference or result was added.

> **Synthetic data.** Every dataset described in this package is synthetic. Results quoted from it demonstrate the method and the system, not findings about real Kenyan schools. The only model figures quoted (R² ≈ 0.64, ROC-AUC ≈ 0.89) are preliminary verification results and are labelled as such wherever they appear.

## 1. Documents

| # | Document | Word (editable) | PDF (print) | Pages |
|---|---|---|---|---|
| 1 | Full Project Proposal | [Project_Proposal.docx](01_project_proposal/Project_Proposal.docx) | [Project_Proposal.pdf](01_project_proposal/Project_Proposal.pdf) | 48 |
| 2 | Concept Note | [Concept_Note.docx](02_concept_note/Concept_Note.docx) | [Concept_Note.pdf](02_concept_note/Concept_Note.pdf) | 7 |
| 3 | Research Methodology | [Research_Methodology.docx](03_research_methodology/Research_Methodology.docx) | [Research_Methodology.pdf](03_research_methodology/Research_Methodology.pdf) | 45 |
| 4 | Software Requirements Specification (v1.1) | [Software_Requirements_Specification.docx](04_software_requirements_specification/Software_Requirements_Specification.docx) | [Software_Requirements_Specification.pdf](04_software_requirements_specification/Software_Requirements_Specification.pdf) | 33 |
| 5 | Feasibility Study | [Feasibility_Study.docx](05_feasibility_study/Feasibility_Study.docx) | [Feasibility_Study.pdf](05_feasibility_study/Feasibility_Study.pdf) | 12 |
| 6 | System Analysis and Design | [System_Analysis_and_Design.docx](06_system_analysis_and_design/System_Analysis_and_Design.docx) | [System_Analysis_and_Design.pdf](06_system_analysis_and_design/System_Analysis_and_Design.pdf) | 62 |
| 7 | Implementation and Management Plan | [Implementation_and_Management_Plan.docx](07_project_management_plan/Implementation_and_Management_Plan.docx) | [Implementation_and_Management_Plan.pdf](07_project_management_plan/Implementation_and_Management_Plan.pdf) | 20 |
| 8 | Testing and Quality Assurance Plan | [Testing_and_Quality_Assurance_Plan.docx](08_testing_and_quality_assurance/Testing_and_Quality_Assurance_Plan.docx) | [Testing_and_Quality_Assurance_Plan.pdf](08_testing_and_quality_assurance/Testing_and_Quality_Assurance_Plan.pdf) | 24 |
| 9 | Security, Privacy and Research Ethics | [Security_Privacy_and_Research_Ethics.docx](09_security_privacy_and_ethics/Security_Privacy_and_Research_Ethics.docx) | [Security_Privacy_and_Research_Ethics.pdf](09_security_privacy_and_ethics/Security_Privacy_and_Research_Ethics.pdf) | 18 |
| 10 | Academic Report Template (editable, Chapters 1–6) | [Academic_Report_Template.docx](10_academic_report_template/Academic_Report_Template.docx) | [Academic_Report_Template.pdf](10_academic_report_template/Academic_Report_Template.pdf) | 28 |

## 2. Presentation

| Item | File |
|---|---|
| Lecturer-ready presentation, 14 slides with speaker notes | [Project_Presentation.pptx](11_presentation/Project_Presentation.pptx) |
| PDF export (exported with Microsoft PowerPoint) | [Project_Presentation.pdf](11_presentation/Project_Presentation.pdf) |

## 3. Supporting materials (`12_supporting_materials/`)

| Item | Files |
|---|---|
| Project summary (2–3 pages of content plus a title page) | [Project_Summary.docx](12_supporting_materials/Project_Summary.docx) · [.pdf](12_supporting_materials/Project_Summary.pdf) |
| Objectives and research questions summary | [Objectives_and_Research_Questions_Summary.docx](12_supporting_materials/Objectives_and_Research_Questions_Summary.docx) · [.pdf](12_supporting_materials/Objectives_and_Research_Questions_Summary.pdf) |
| Dataset documentation and data dictionary | [Dataset_Documentation_and_Data_Dictionary.docx](12_supporting_materials/Dataset_Documentation_and_Data_Dictionary.docx) · [.pdf](12_supporting_materials/Dataset_Documentation_and_Data_Dictionary.pdf) |
| Glossary | [Project_Glossary.docx](12_supporting_materials/Project_Glossary.docx) · [.pdf](12_supporting_materials/Project_Glossary.pdf) |
| Supervisor review checklist (28 items) | [Supervisor_Review_Checklist.docx](12_supporting_materials/Supervisor_Review_Checklist.docx) · [.pdf](12_supporting_materials/Supervisor_Review_Checklist.pdf) |
| Diagram collection (all 29 figures, print layout) | [Diagram_Collection.docx](12_supporting_materials/Diagram_Collection.docx) · [.pdf](12_supporting_materials/Diagram_Collection.pdf) |
| Timeline / Gantt chart | `diagrams/project_gantt_chart` (.mmd source, .png, .svg, .pdf) |
| Architecture diagram | `diagrams/system_architecture` (.mmd, .png, .svg, .pdf) |
| Data science workflow diagram | `diagrams/data_science_workflow` (.mmd, .png, .svg, .pdf) |
| ER diagram | `diagrams/entity_relationship_diagram` (key attributes) and `entity_relationship_diagram_detailed` (all attributes); source `entity_relationship_diagram.mmd` |
| All other diagrams | `diagrams/`: 28 source blocks (27 Mermaid, 1 PlantUML) → 29 figures. Each has its editable source (.mmd / .puml) and PNG (160–300 dpi), SVG and PDF exports; `diagram_manifest.json` maps every figure to its source file and block |

## 4. Formatting applied (proposed defaults)

These are **proposed formatting defaults**. They are not official Egerton University rules, which have not yet been obtained. Change them to the official guidelines when available.

| Element | Applied |
|---|---|
| Paper and margins | A4; 1 inch on all sides (a wider binding margin may be required by the guidelines) |
| Font | Times New Roman: body 12 pt; chapter headings 14 pt bold; sub-headings 12 pt bold |
| Spacing and alignment | 1.5 line spacing, justified body text; single spacing in tables and captions |
| Page numbers | Title page counted but not numbered; lower-case roman numerals on the preliminary pages; arabic numerals from 1 at the first chapter; bottom centre |
| Contents | Automatic table of contents, list of tables and list of figures (Word fields, updated before export) |
| Captions | Numbered by chapter (Table 3.1 above tables; Figure 3.1 below figures); appendices A.1, B.1 |
| Wide figures | On landscape pages, with a pointer to the full-size vector PDF |
| References | APA 7th edition, hanging indent; each document lists the verified entries it cites |

## 5. Identity details, signatures and remaining highlighted items

**Identity details.** Every title page, the proposal's and report template's declaration and supervisor's approval pages, the concept note, the project summary, the supervisor review checklist and presentation slide 1 use the confirmed details: Hashim Baya Nassoro, S13/02928/23, Faculty of Science, Department of Computer Science, BSc Computer Science, supervisor Dr. Bosire. They are defined once in `_source/tools/build_docs.py` (title pages) and written in the document sources, so a rebuild keeps them.

**Deliberately omitted (not supplied or not verified):** a submission date, and any approval date or approval reference. The degree programme (BSc Computer Science) was confirmed on 2026-12-06 and appears on every title page and in the proposal and report statements.

**To be completed by hand on the printed copies:**

| Item | Where |
|---|---|
| Student's signature and date | Declaration: Project Proposal, Report Template |
| Supervisor's signature and date | Supervisor's Approval: Project Proposal, Report Template |
| Review date, comments and signature | Supervisor Review Checklist |

No signature, signature image or signing date has been created, and no document states that Dr. Bosire has signed or certified it.

**Remaining highlighted [placeholders].** Only the **Academic Report Template** (Document 10) still contains highlighted items. Each is a section to be written after the research and implementation have actually been carried out: the abstract, chapter-writing guidance, and the results, testing and evaluation tables (marked *post-implementation*). They are kept on purpose so that no result is presented before it exists.

## 6. Items needing supervisor or university confirmation

1. **E1 — Egerton University ethics procedure** for usability sessions with participants. Required before any Phase H session; stated in the proposal, the testing plan and the security and ethics document.
2. Egerton University **report and proposal guidelines**: formatting, margins, chapter structure (the report template uses six chapters, re-arranged from the five-chapter proposal in FINAL_REPORT_STRUCTURE.md), word limits and citation style.
3. Whether the department prescribes its own **declaration or approval wording** (the wording supplied by the student is used).
4. Mapping of the **relative-week plan** to the academic calendar.
5. Open reference points: the **Coleman et al. (1966)** co-author list, the **Harris et al. (2020)** author order, and a verified source for the **SUS** instrument and its benchmark of 68.
6. A written record of the supervisor's approvals, to be filed with the project records (the repository records the approvals on the author's instruction; no approval document or signature has been created).

## 7. Quality checks performed

| Check | Result |
|---|---|
| Files open | Every .docx was opened, its fields were updated and it was exported to PDF by Microsoft Word; the .pptx was opened and exported by Microsoft PowerPoint |
| Pagination | Script check of every PDF: roman numerals on the preliminary pages, arabic numbering continuous from 1 (including across landscape pages), no unresolved field text, no blank pages. Short pages: a few chapter-end pages hold one or two lines, and appendix pages of the template hold one placeholder |
| Tables and figures | No text or image beyond the margins; tables repeat their header row and rows do not split across pages; captions numbered by chapter |
| Diagram legibility | Contact sheets of all pages inspected; wide diagrams on landscape pages. The three sequence diagrams and the detailed ERD have small text when printed on A4; their full-size vector PDFs in `diagrams/` can be printed on A3 |
| Content | Title identical in every file; the synthetic-data disclosure present in every document; the only model figures are the labelled preliminary ones; no causal wording |
| References | Each reference list is built automatically from the verified entries in `docs/REFERENCES.md`: the works cited in the document's own text plus the reference lists of the approved source documents it includes in full. A script check found no author–year citation without an entry |
| Requirement IDs | FR/NFR/UC/TC identifiers are taken verbatim from the SRS, use cases, RTM and test plan |

## 8. How the package was produced, and how to rebuild it

| Path | Purpose |
|---|---|
| `_source/documents/*.md` | Markdown source of each document: front matter, new prose, and `::include` directives that pull sections from the approved files |
| `_source/tools/diagrams.py` | Renders every Mermaid/PlantUML block from the approved sources with matplotlib (local; no online renderer) |
| `_source/tools/build_docs.py` | Builds the .docx files (styles, title pages, sections, TOC and caption fields, tables, figures, references) |
| `_source/tools/update_and_export.ps1` | Opens each .docx in Microsoft Word, updates its fields and exports the PDF |
| `_source/tools/build_presentation.py`, `export_pptx.ps1` | Build the presentation and export it with Microsoft PowerPoint |
| `_source/tools/qc_pdf.py` | Pagination and layout checks on the PDFs |
| `_source/tools/scrub_metadata.py` | Clears the "last modified by" property that Office writes, so no local account name is distributed |
| `_source/tools/make.sh` | Build, export and check one document |

Rebuild everything (Windows, with Python, python-docx, python-pptx, matplotlib, pymupdf and Microsoft Office):

```
cd deliverables/academic_submission/_source/tools
python diagrams.py
python build_docs.py
powershell -ExecutionPolicy Bypass -File update_and_export.ps1 <each .docx>
python build_presentation.py
powershell -ExecutionPolicy Bypass -File export_pptx.ps1 ../../11_presentation/Project_Presentation.pptx
python qc_pdf.py ../../*/*.pdf
python scrub_metadata.py ../../*/*.docx ../../11_presentation/*.pptx
```

The diagrams were rendered with the project's own matplotlib renderer because Node.js and Java (needed by the Mermaid and PlantUML tools) are not installed, and an online renderer was not used. The layout of each figure therefore differs from what Mermaid itself would draw, but the nodes, edges and labels are those of the approved sources.

## 9. Changes made to approved files

Two one-line consistency corrections were made in the approved documents:

- `pre_development/04_requirements/SRS.md`: the header line read "Version: 1.0 (pre-development baseline)" while the status and revision table record v1.1. It now reads "Version: 1.1 (approved baseline; 1.0 was the pre-development baseline)". No requirement changed.
- `pre_development/12_academic_documentation/FINAL_REPORT_STRUCTURE.md`: the proposed margin default now matches the 1-inch margins specified for this package, and notes that the guidelines may require a 1.5-inch binding margin.
