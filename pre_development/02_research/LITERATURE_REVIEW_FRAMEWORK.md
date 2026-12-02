# Literature Review Framework

This framework structures Chapter Two of the final report. For each theme it gives the guiding questions, the key concepts to cover, **seed sources** (well-known publications to be retrieved and verified) and the expected contribution to the project. Seed sources are starting points, not a finished bibliography. Every source must be read and verified before citation (see [LITERATURE_SEARCH_STRATEGY.md](LITERATURE_SEARCH_STRATEGY.md)).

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
| 2.12 | Feature engineering | How are informative, leakage-free features built? | Ratios, composites, transformations, timing | Kaufman et al. (2012); Kuhn & Johnson (2019) *(verify)* | Grounds the feature plan |
| 2.13 | Model evaluation | How are models validly evaluated? | Cross-validation, grouped/temporal CV, baselines | Roberts et al. (2017); James et al. (2021) | Grounds the evaluation design |
| 2.14 | Decision-support systems in education | What makes a DSS useful and trusted? | DSS components, human-in-the-loop | Power (2002); learning-analytics dashboard studies *(to source)* | Frames the system's role |
| 2.15 | Educational analytics and SDG 4 | How do analytics support SDG 4 monitoring? | Indicators 4.1, 4.5, 4.a.1, 4.c.1 | UNESCO UIS SDG 4 indicator documentation *(to source)* | Grounds the SDG alignment |
| 2.16 | Ethics in educational data analytics | What ethical issues arise? | Privacy, consent, bias, transparency | Slade & Prinsloo (2013); Baker & Hawn (2022); Kenya Data Protection Act 2019 | Grounds the ethics design |
| 2.17 | Limitations of predictive models in education | Where do models fail? | Confounding, distribution shift, self-fulfilling prophecy | Shmueli (2010); Baker & Hawn (2022) | Frames the limitations and human oversight |
| 2.18 | Synthetic data in research and development | When is synthetic data appropriate? | Fidelity, utility, privacy | Jordon et al. (2022) *(verify)* | Justifies the dataset strategy |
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
- Use APA 7th edition (or the university's required style).

## Seed bibliography (to verify)

- Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*, 1052–1092.
- Baker, R. S. J. d., & Yacef, K. (2009). The state of educational data mining in 2009: A review and future visions. *Journal of Educational Data Mining, 1*(1), 3–17.
- Coleman, J. S., et al. (1966). *Equality of educational opportunity*. U.S. Government Printing Office.
- Duflo, E., Dupas, P., & Kremer, M. (2015). School governance, teacher incentives, and pupil–teacher ratios. *Journal of Public Economics, 123*, 92–110.
- Glewwe, P., Hanushek, E. A., Humpage, S., & Ravina, R. (2013). School resources and educational outcomes in developing countries. In P. Glewwe (Ed.), *Education policy in developing countries*. University of Chicago Press.
- Glewwe, P., Kremer, M., & Moulin, S. (2009). Many children left behind? Textbooks and test scores in Kenya. *American Economic Journal: Applied Economics, 1*(1), 112–135.
- Hanushek, E. A. (1997). *Educational Evaluation and Policy Analysis, 19*(2), 141–164.
- Hanushek, E. A. (2003). *The Economic Journal, 113*(485), F64–F98.
- Hastie, T., Tibshirani, R., & Friedman, J. (2009). *The elements of statistical learning* (2nd ed.). Springer.
- Hedges, L. V., Laine, R. D., & Greenwald, R. (1994). *Educational Researcher, 23*(3), 5–14.
- Hosmer, D. W., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied logistic regression* (3rd ed.). Wiley.
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning* (2nd ed.). Springer.
- Jordon, J., et al. (2022). *Synthetic data — what, why and how?* arXiv:2205.03257.
- Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining. *ACM TKDD, 6*(4), Article 15.
- Kuhn, M., & Johnson, K. (2019). *Feature engineering and selection: A practical approach for predictive models*. CRC Press.
- Little, R. J. A., & Rubin, D. B. (2019). *Statistical analysis with missing data* (3rd ed.). Wiley.
- Power, D. J. (2002). *Decision support systems: Concepts and resources for managers*. Quorum Books.
- Roberts, D. R., et al. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929.
- Romero, C., & Ventura, S. (2010). Educational data mining: A review of the state of the art. *IEEE Transactions on Systems, Man, and Cybernetics, Part C, 40*(6), 601–618.
- Romero, C., & Ventura, S. (2020). Educational data mining and learning analytics: An updated survey. *WIREs Data Mining and Knowledge Discovery, 10*(3), e1355.
- Rubin, D. B. (1976). Inference and missing data. *Biometrika, 63*(3), 581–592.
- Saito, T., & Rehmsmeier, M. (2015). The precision-recall plot is more informative than the ROC plot when evaluating binary classifiers on imbalanced datasets. *PLOS ONE, 10*(3), e0118432.
- Shmueli, G. (2010). To explain or to predict? *Statistical Science, 25*(3), 289–310.
- Slade, S., & Prinsloo, P. (2013). Learning analytics: Ethical issues and dilemmas. *American Behavioral Scientist, 57*(10), 1510–1529.
- Tukey, J. W. (1977). *Exploratory data analysis*. Addison-Wesley.
- UNESCO. (2016). *Education 2030: Incheon Declaration and Framework for Action*.
- United Nations. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development* (A/RES/70/1).
- Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy. *Journal of Management Information Systems, 12*(4), 5–33.
- Wickham, H. (2014). Tidy data. *Journal of Statistical Software, 59*(10).
