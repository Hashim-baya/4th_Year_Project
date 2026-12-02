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

**Rule:** no reference, DOI or claim is cited until it has been checked against the original source. All sources named in the pre-development documents are **well-known publications provided as seeds**. Each must still be confirmed (authors, year, title, venue, volume and pages, DOI), and the specific claim checked against the text.

| Reference (short) | Used for | Status | Checked by / date |
|---|---|---|---|
| United Nations (2015) A/RES/70/1 | SDG 4 targets | To confirm | |
| UNESCO (2016) Incheon Declaration & FFA | SDG 4 framework | To confirm | |
| Hanushek (1997, 2003) | Mixed resource evidence | To confirm | |
| Hedges, Laine & Greenwald (1994) | Positive associations (meta-analysis) | To confirm | |
| Glewwe et al. (2013) | LMIC resource review | To confirm | |
| Glewwe, Kremer & Moulin (2009) | Kenya textbooks | To confirm | |
| Duflo, Dupas & Kremer (2015) | Kenya PTR experiment | To confirm | |
| Coleman et al. (1966) | School effects | To confirm | |
| Baker & Yacef (2009); Romero & Ventura (2010, 2020) | EDM | To confirm | |
| Shmueli (2010) | Explain vs predict | To confirm | |
| Kaufman et al. (2012) | Leakage | To confirm | |
| Roberts et al. (2017) | Grouped and temporal CV | To confirm | |
| Hosmer et al. (2013); James et al. (2021); Hastie et al. (2009) | Methods | To confirm | |
| Saito & Rehmsmeier (2015) | PR curves | To confirm | |
| Rubin (1976); Little & Rubin (2019) | Missing data | To confirm | |
| Wang & Strong (1996) | Data quality | To confirm | |
| Tukey (1977); Wickham (2014) | EDA, tidy data | To confirm | |
| Slade & Prinsloo (2013); Baker & Hawn (2022) | Ethics, bias | To confirm | |
| Power (2002) | DSS | To confirm | |
| Chapman et al. (2000) | CRISP-DM | To confirm | |
| Jordon et al. (2022) | Synthetic data | To confirm | |
| Kuhn & Johnson (2019) | Feature engineering | To confirm | |
| Kitchenham & Charters (2007) | Review method | To confirm | |
| Kenya Data Protection Act (2019); Basic Education Act (2013) | Legal context | To confirm on Kenya Law | |
| Pedregosa et al. (2011); McKinney (2010); Harris et al. (2020) | Software citations | To confirm | |

## References

- Kitchenham, B., & Charters, S. (2007). *Guidelines for performing systematic literature reviews in software engineering* (EBSE Technical Report EBSE-2007-01). Keele University and Durham University.
