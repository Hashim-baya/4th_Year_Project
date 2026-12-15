# Literature Search Strategy

A structured search, adapted from systematic-review guidance for software engineering (Kitchenham & Charters, 2007) and scaled to a final-year project.

## 1. Databases and sources

| Source | Use |
|---|---|
| Google Scholar | Broad discovery; citation chaining ("cited by") |
| IEEE Xplore | EDM, prediction systems, software and decision-support systems |
| ACM Digital Library | Learning analytics, HCI of dashboards, data leakage |
| ScienceDirect | Education economics, computers & education journals |
| SpringerLink | EDM and AI-in-education journals and books |
| ERIC | Education research (resources, school effectiveness) |
| UNESCO / UNESCO Institute for Statistics | SDG 4 indicators, EMIS guidance |
| World Bank Open Knowledge Repository | Education finance, service delivery, learning outcomes |
| Government sources (Kenya Ministry of Education, KNBS, Kenya Law) | Official statistics and legislation (Basic Education Act 2013, Data Protection Act 2019) |
| University library catalogue | Textbooks on statistics and ML |

## 2. Keywords

| Concept block | Keywords and synonyms |
|---|---|
| A. Unit | school-level, school, institution, "school performance" |
| B. Resources | "school resources", "pupil-teacher ratio", textbooks, "school infrastructure", "school funding", "education finance", "teacher qualification" |
| C. Outcome | "examination performance", "academic achievement", "test scores", "student outcomes" |
| D. Methods | "educational data mining", "learning analytics", "predictive analytics", "linear regression", "logistic regression", "early warning system", "risk classification" |
| E. Context | Kenya, "sub-Saharan Africa", "developing countries", "low- and middle-income countries" |
| F. Quality and ethics | "data quality", "missing data", "data leakage", "algorithmic bias", "learning analytics ethics" |
| G. System | "decision support system", dashboard, "education management information system", EMIS |

## 3. Search combinations (examples)

1. `("school resources" OR "pupil-teacher ratio" OR textbooks) AND ("academic achievement" OR "test scores") AND (Kenya OR "sub-Saharan Africa")`
2. `("educational data mining" OR "learning analytics") AND ("school performance" OR "academic performance") AND (regression OR prediction)`
3. `("logistic regression") AND ("at risk" OR underperform* OR "early warning") AND (school OR education)`
4. `("decision support system" OR dashboard) AND (education OR school) AND ("resource allocation" OR planning)`
5. `("data quality" OR "missing data") AND ("education management information system" OR EMIS OR "administrative data")`
6. `("data leakage" OR "grouped cross-validation" OR "temporal validation") AND (prediction OR "machine learning")`
7. `("algorithmic bias" OR fairness OR ethics) AND ("learning analytics" OR "educational data mining")`

Adapt the syntax per database (for example, IEEE "Command Search", ERIC descriptors).

## 4. Inclusion and exclusion criteria

| Inclusion | Exclusion |
|---|---|
| Peer-reviewed journal articles, conference papers, books from academic publishers, and official reports (UN, UNESCO, World Bank, government) | Blogs, opinion pieces, predatory journals, sources without an identifiable author or publisher |
| Addresses at least one concept block relevant to an RQ | Only student-level psychological factors with no link to school resources or methods |
| English language (or with a reliable translation) | Inaccessible full text where the claim cannot be checked |
| Methodologically transparent | Duplicates (keep the most complete version) |

## 5. Publication date considerations

- **Methods and EDM/learning analytics:** prefer 2010–present. Foundational classics are allowed (Rubin, 1976; Tukey, 1977; Coleman et al., 1966).
- **Context statistics (Kenya):** prefer the most recent official releases (ideally within 5 years), noting curriculum reforms.
- **Resource–achievement evidence:** include seminal reviews regardless of date, plus recent studies.

## 6. Relevance criteria (screening score 0–2 each; include if ≥ 4 of 8)

1. Addresses school-level resources or performance.
2. Uses or reviews regression, classification or EDM methods.
3. Relevant context (Kenya, Sub-Saharan Africa or LMIC) or methodological generality.
4. Addresses data quality, evaluation validity, ethics or decision support.

## 7. Evidence quality assessment

| Criterion | Questions |
|---|---|
| Source credibility | Peer-reviewed? Reputable publisher? Official statistics? |
| Design strength | Experimental, quasi-experimental, correlational or descriptive? (Causal claims need stronger designs.) |
| Data | Sample size, representativeness, data-quality reporting |
| Analysis | Appropriate methods? Validation? Leakage controls? |
| Transparency | Data and code availability; reproducibility |
| Consistency | Are the findings consistent with other studies? |

Record a quality rating (High / Medium / Low) for each included source.

## 8. Process and records

1. Run the searches and export results (RIS/BibTeX) to a reference manager (Zotero recommended).
2. Remove duplicates, then screen titles and abstracts against the criteria.
3. Screen full texts, then extract data into the related-studies template.
4. Use backward and forward citation chaining.
5. Keep a PRISMA-style count (identified → screened → eligible → included) for the methodology chapter.

## 9. Reference verification register

**Rule:** no reference, DOI or claim is cited until it has been checked against the original source.

**Status (2026-12-03):** all works cited in the pre-development package were checked against Crossref, publisher, catalogue and official records. They are bibliographically verified, and the claims attributed to them agree with their abstracts or official summaries. The checks led to the following corrections:

- incomplete titles completed and DOIs and pages added;
- the Slade & Prinsloo (2013) pages corrected (1510–1529, per Crossref);
- the Glewwe et al. (2013) and Duflo, Dupas & Kremer (2015) claims reworded to match the findings;
- OWASP Top 10:2021 replaced by OWASP Top 10:2025.

Open points: confirm the Coleman et al. (1966) co-author list on the title page, and the Harris et al. (2020) author order. The full register, with notes for each reference, is in [REFERENCES.md](../../docs/REFERENCES.md).

**Remaining duty in Phase A:** read each source in full before citing it in the report. Record page numbers for direct quotations. Add new sources from the structured search to the register using the same checks.

## References

- Kitchenham, B., & Charters, S. (2007). *Guidelines for performing systematic literature reviews in software engineering* (Version 2.3, EBSE Technical Report EBSE-2007-01). Keele University and Durham University.
