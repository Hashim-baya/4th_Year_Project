# Documentation Audit Report

**Date:** 2026-12-03 · **Scope:** every document in `pre_development/`, `dataset/` (documentation, scripts, validation), `docs/` and `README.md`.
**Purpose:** before the approved pre-development package was finalised, it was re-audited independently, without assuming that earlier reports of completion were correct. This report records what was checked, what was found and how each finding was resolved.

## 1. Method

| Check | How |
|---|---|
| Links and anchors | Script: every relative Markdown link and `#anchor` resolved against the files and headings |
| Requirement, test and traceability counts | Script: FR/NFR/UC/TC identifiers counted and cross-referenced between the SRS, the RTM and the test plan (including range notation such as "FR-UA-01 … 05") |
| Design consistency | Script: ERD entities vs the database table list; API endpoints counted and checked for duplicates; role names compared across documents |
| Diagrams | Static syntax check of every Mermaid and PlantUML block; heading and caption check. **No rendering** (see §4) |
| References | Each cited work checked against Crossref and publisher, library, UN/UNESCO, Kenya Law, W3C and OWASP records; the attributed claim compared with the abstract or official summary |
| Dataset | Regeneration with the documented seed; the existing validator; a new, independent integrity script that does not reuse the generator or the validator |
| Preliminary results | Re-ran the validator's model check and compared every reported figure with its output |
| Scope | Repository searched for application code (front end, back end, migrations, ML application pipeline) |

## 2. Findings and resolutions

| # | Area | Finding | Severity | Resolution |
|---|---|---|---|---|
| A1 | Approvals | The documents still described the scope, SRS, synthetic data and underperformance definition as "awaiting approval" | High | Approval recorded (PID v1.1, SRS v1.1, dataset report, modelling plan, readiness report) |
| A2 | References | Claims attributed to Glewwe et al. (2013), Glewwe, Kremer & Moulin (2009) and Duflo, Dupas & Kremer (2015) were over-simplified or wrong | High | Rewritten to match the studies' published findings |
| A3 | References | Shmueli (2010) and Baker & Hawn (2022) were cited for claims they do not directly make | Medium | Reframed as the project's design reasoning, with the sources cited only for what they support |
| A4 | References | OWASP Top 10:2021 cited; the 2025 edition supersedes it | Medium | Updated to OWASP Top 10:2025, with categories remapped (A01 Broken Access Control, A03 Software Supply Chain Failures, A05 Injection) |
| A5 | References | Incomplete entries (missing issues, pages, DOIs, authors); page-range errors (Slade & Prinsloo) | Medium | Completed in APA 7 in a consolidated [REFERENCES.md](../../docs/REFERENCES.md); DOIs that could not be confirmed were left out rather than guessed |
| A6 | References | No source for the SDG 4.a.1 and 4.c.1 definitions; the 4.a.1 wording was imprecise | Medium | UIS metadata cited; wording corrected (seven service types; minimum organised teacher training) |
| A7 | Methodology | No dedicated research methodology document | Medium | [RESEARCH_METHODOLOGY.md](../02_research/RESEARCH_METHODOLOGY.md) created |
| A8 | Dataset | The cleaning rule "keep the first" for conflicting duplicates is wrong for this file: the inserted copy comes first in 102 of 200 groups | High | Found by the new integrity script. Rule changed to "keep the copy consistent with its component totals" (recovers 194/200) in FR-DC-02, the methodology, the quality report and the usage guide; test TC-DC-02 expects ≥ 194/200 |
| A9 | Dataset | The generation report said 24 rows were clipped at 0; actually 3 rows are at 0 and 24 are ≤ 10 | Low | Corrected |
| A10 | Dataset | Byte hashes differ between Windows and Linux/macOS because of CRLF line endings | Low | Documented; LF-normalised SHA-256 hashes published in the integrity report |
| A11 | Preliminary results | R² 0.64 and ROC-AUC 0.89 were called "verified baselines" without their procedure or caveats | High | Relabelled "preliminary synthetic-data results" everywhere; procedure and three caveats documented (ML_DATA_PREPARATION_PLAN.md §12) |
| A12 | Traceability | 4 Should-level FRs (FR-DM-09, FR-EDA-10, FR-MT-12, FR-PR-02) had no test case | Medium | TC-DM-06, TC-EDA-06, TC-MT-09 and TC-PR-05 added (85 → 89 test cases); RTM rows updated |
| A13 | Testing | TC-MT-07 used the wrong null-target count; performance tests TC-PERF-02/03 were not traced | Low | Corrected to 1,600 after cleaning; traced in the RTM |
| A14 | Roles | "Admin" and "Administrator" were used inconsistently | Low | "Administrator" used throughout (sitemap, test plan) |
| A15 | Research objectives | SO1 counted 22 literature themes; 18 are substantive (§2.2–2.19) | Low | Corrected |
| A16 | Diagrams | Most diagrams had no numbered caption; one Mermaid label had unquoted special characters | Low | Captions added to all 28 diagrams; label quoted |
| A17 | Data science | No notebook plan or workflow diagram | Medium | Notebooks 01–08 and a workflow figure added (DATA_SCIENCE_METHODOLOGY.md §8.0) |
| A18 | Academic | No formatting specification; university not named | Medium | Proposed formatting defaults (Times New Roman 12 pt, etc.) added, **pending Egerton University guidelines** |
| A19 | Ethics | The ethics section did not state its status | Medium | Status table added; usability tests gated on the Egerton procedure (E1) |
| A20 | Environment | The documented Python 3.12 is registered but does not start | Medium | Recorded (risk R17, readiness item 29); Phase C can use Python 3.15.2 |

## 3. Checks that passed without changes

- No broken links or anchors.
- 111 FRs (75 Must / 31 Should / 5 Could), 23 NFRs, 13 use cases; after A12, every Must and Should FR has a test case.
- 17 database tables, consistent with the ERD; 70 unique API endpoints, none duplicated.
- Dataset: regenerated byte-for-byte; validator 43/43 on the reference file; integrity 31/31 after the script was corrected (its first version wrongly assumed the first duplicate is the original, which is how A8 was found).
- Preliminary results reproduced exactly (R² 0.6406, ROC-AUC 0.8931).
- No application code in the repository.

## 4. Limits of this audit

- **Diagram rendering was not checked.** Mermaid and PlantUML need Node.js or Java, which are not installed. Online renderers were not used, so that project content was not published without the author's consent.
- **References were verified at the bibliographic and abstract level, not by reading the full texts.**
- **Open points:** the Coleman et al. (1966) co-author list; the Harris et al. (2020) author order; the SUS source.
- **Egerton University requirements** (report format, ethics procedure) were not available. Nothing was assumed about them beyond the labelled defaults.
