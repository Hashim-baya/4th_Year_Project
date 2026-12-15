# Literature Review Framework

This framework structures Chapter Two of the final report. For each theme it gives the guiding questions, the key concepts to cover, **seed sources** and the expected contribution to the project. The seed sources' bibliographic details, and the claims this package attributes to them, were verified on 2026-12-03 (see the register in [REFERENCES.md](../../docs/REFERENCES.md)). They are starting points, not a finished bibliography. Each source must still be read in full before it is cited in the report, and the structured search ([LITERATURE_SEARCH_STRATEGY.md](LITERATURE_SEARCH_STRATEGY.md)) must add the sources marked *(to source)*.

## Proposed chapter structure

| § | Theme | Guiding questions | Key concepts | Seed sources (verify) | Contribution |
|---|---|---|---|---|---|
| 2.1 | Introduction | What is reviewed and why? | Scope, search method | — | Orients the reader |
| 2.2 | Educational performance analytics | How is school performance measured and analysed? | Mean scores, value-added, school effectiveness | Coleman et al. (1966); Romero & Ventura (2020) | Defines the target variable and its limits |
| 2.3 | Educational resource disparities | How are resources distributed, and how are disparities measured? | Equity vs equality, disparity ratios, SDG 4.5 | UNESCO (2016); UN (2015); official Kenyan statistics *(to source)* | Grounds RQ1 and the disparity metrics |
| 2.4 | Resources and achievement | What is known about resource–outcome associations? | Education production function, mixed evidence, heterogeneity | Hanushek (1997, 2003); Hedges et al. (1994); Glewwe et al. (2013); Glewwe, Kremer & Moulin (2009); Duflo, Dupas & Kremer (2015) | Grounds RQ2, the feature choice and caution about causality |
| 2.5 | Data-driven education planning | How are data used in planning and resource allocation? | EMIS, evidence-based policy | UNESCO EMIS publications *(to source)*; World Bank education publications *(to source)* | Context for the decision-support role |
| 2.6 | Educational data quality | What makes education data fit for use? | Accuracy, completeness, consistency; missing-data mechanisms | Wang & Strong (1996); Rubin (1976); Little & Rubin (2019) | Grounds the validation and cleaning design (RQ5) |
| 2.7 | Educational data mining (EDM) | What methods does EDM use, and for what tasks? | Prediction, clustering, relationship mining | Baker & Yacef (2009); Romero & Ventura (2010, 2020) | Positions the project within EDM |
| 2.8 | Predictive analytics in education | What prediction tasks and pitfalls exist? | Early warning systems, explain vs predict | Shmueli (2010); early-warning literature *(to source)* | Frames the predictive aims |
| 2.9 | Regression for performance prediction | When is Linear Regression appropriate? | OLS assumptions, multicollinearity, diagnostics | James et al. (2021); Hastie et al. (2009) | Justifies the SO4 method |
| 2.10 | Logistic Regression for risk classification | How is LR used for binary risk? | Log-odds, thresholds, class imbalance, calibration | Hosmer, Lemeshow & Sturdivant (2013); Saito & Rehmsmeier (2015) | Justifies the SO5 method and metrics |
| 2.11 | Exploratory Data Analysis | Role of EDA in understanding data | Distributions, robust statistics, visualisation | Tukey (1977); Wickham (2014) | Grounds the EDA module |
| 2.12 | Feature engineering | How are informative, leakage-free features built? | Ratios, composites, transformations, timing | Kaufman et al. (2012); Kuhn & Johnson (2019) | Grounds the feature plan |
| 2.13 | Model evaluation | How are models validly evaluated? | Cross-validation, grouped/temporal CV, baselines | Roberts et al. (2017); James et al. (2021) | Grounds the evaluation design |
| 2.14 | Decision-support systems in education | What makes a DSS useful and trusted? | DSS components, human-in-the-loop | Power (2002); learning-analytics dashboard studies *(to source)* | Frames the system's role |
| 2.15 | Educational analytics and SDG 4 | How do analytics support SDG 4 monitoring? | Indicators 4.1, 4.5, 4.a.1, 4.c.1 | UNESCO Institute for Statistics (n.d.-a, n.d.-b); further UIS SDG 4 documentation *(to source)* | Grounds the SDG alignment |
| 2.16 | Ethics in educational data analytics | What ethical issues arise? | Privacy, consent, bias, transparency | Slade & Prinsloo (2013); Baker & Hawn (2022); Kenya Data Protection Act 2019 | Grounds the ethics design |
| 2.17 | Limitations of predictive models in education | Where do models fail? | Confounding, distribution shift, self-fulfilling prophecy | Shmueli (2010); Baker & Hawn (2022) | Frames the limitations and human oversight |
| 2.18 | Synthetic data in research and development | When is synthetic data appropriate? | Fidelity, utility, privacy | Jordon et al. (2022) | Justifies the dataset strategy |
| 2.19 | Related systems and studies | What comparable tools and studies exist? | Comparison table | To be compiled through the search | Basis for the research gap |
| 2.20 | Research gap | What is missing? | — | Synthesis | See [RESEARCH_GAP_ANALYSIS.md](RESEARCH_GAP_ANALYSIS.md) |
| 2.21 | Conceptual framework | How do the concepts relate? | — | — | See [CONCEPTUAL_FRAMEWORK.md](CONCEPTUAL_FRAMEWORK.md) |
| 2.22 | Summary | — | — | — | — |

## Related-studies comparison template (for §2.19)

| Author (year) | Context / country | Data level | Method | Target | Key result | Limitation | Relevance |
|---|---|---|---|---|---|---|---|
| *(fill from verified sources)* | | | | | | | |

## Writing guidance

- Synthesise by theme, not by paper. Compare and contrast findings.
- Report mixed evidence honestly (for example, resource effects are context-dependent).
- Mark Kenyan contextual claims with official sources. Do not use the synthetic dataset as evidence.
- Use APA 7th edition unless Egerton University requires another style (the guidelines have not yet been obtained).

## Seed bibliography

The full, verified APA 7 entries (with DOIs where confirmed) are in [REFERENCES.md](../../docs/REFERENCES.md). Seed sources by theme:

| Theme | Seed sources |
|---|---|
| Performance analytics, EDM | Coleman et al. (1966); Baker & Yacef (2009); Romero & Ventura (2010, 2020) |
| Resources and achievement | Hanushek (1997, 2003); Hedges et al. (1994); Glewwe et al. (2013); Glewwe, Kremer & Moulin (2009); Duflo, Dupas & Kremer (2015) |
| SDG 4 | United Nations General Assembly (2015); UNESCO (2016); UNESCO Institute for Statistics (n.d.-a, n.d.-b) |
| Data quality, missing data | Wang & Strong (1996); Rubin (1976); Little & Rubin (2019) |
| Methods | James et al. (2021); Hastie et al. (2009); Hosmer, Lemeshow & Sturdivant (2013); Tukey (1977); Wickham (2014); Kuhn & Johnson (2019) |
| Validity of evaluation | Shmueli (2010); Kaufman et al. (2012); Roberts et al. (2017); Saito & Rehmsmeier (2015) |
| DSS, ethics, synthetic data | Power (2002); Slade & Prinsloo (2013); Baker & Hawn (2022); Jordon et al. (2022); Republic of Kenya (2019) |

**What the seed sources support (abstract-level check, 2026-12-03):**

- The resource–achievement evidence is **mixed**. Hanushek (1997) finds no strong or consistent relationship once family inputs are accounted for. Hedges et al. (1994) re-analyse largely the same studies and find systematic positive relations.
- Glewwe et al. (2013) find that most inputs are statistically insignificant in the higher-quality studies. The exceptions include desk availability, teachers' subject knowledge and teacher absence.
- The Kenyan experiments show **heterogeneous** effects. Textbooks did not raise average scores; gains were concentrated among stronger pupils (Glewwe, Kremer & Moulin, 2009). Contract teachers raised scores, while pupils who stayed with civil-service teachers in smaller classes gained little (Duflo, Dupas & Kremer, 2015).
- None of these sources justifies a causal claim made from this project's synthetic data.
