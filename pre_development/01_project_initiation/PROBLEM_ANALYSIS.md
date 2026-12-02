# Problem Analysis

This document analyses the problem the system addresses. Statements are classified as:

- **[Established]**: supported by widely cited literature or authoritative sources (listed at the end);
- **[Requires verification]**: plausible for the Kenyan context but needing specific empirical evidence before it appears in the final report;
- **[Design reasoning]**: argument made by the project team, not an empirical claim.

---

## 1. Unequal access to educational resources

- **[Established]** Inequality in school inputs (teachers, materials, facilities, funding) is a long-standing concern of education policy. SDG 4 explicitly targets equitable access (Target 4.5), adequate facilities (4.a) and qualified teachers (4.c) (United Nations, 2015; UNESCO, 2016).
- **[Established]** Evidence on how strongly resources relate to outcomes is mixed. Reviews report inconsistent associations for many inputs (Hanushek, 1997, 2003), while meta-analytic re-examinations find positive associations for some (Hedges, Laine & Greenwald, 1994). A review of developing-country studies found that most measured school and teacher characteristics had statistically insignificant effects in the higher-quality studies. The exceptions included desk availability, teachers' subject knowledge and teacher absence (Glewwe et al., 2013).
- **[Established]** Kenyan experimental evidence shows that resource effects can be heterogeneous. Providing textbooks did not raise average test scores; gains were concentrated among pupils who were already high-achieving (Glewwe, Kremer & Moulin, 2009). In another experiment, hiring contract teachers reduced grade-one class sizes, but pupils who stayed with civil-service teachers gained little, while pupils taught by the locally hired contract teachers gained; a governance intervention reduced the civil-service teachers' counter-responses (Duflo, Dupas & Kremer, 2015).
- **[Requires verification]** Specific magnitudes of disparities between Kenyan counties, urban and rural areas, or public and private schools (for example pupil–teacher ratios or textbook ratios by county). These must be sourced from official statistics, such as Ministry of Education / KNBS statistical publications, before being quoted. **This project's synthetic data must not be used as evidence for them.**

**Implication [Design reasoning]:** Because resource–outcome relationships are context-dependent and confounded, a useful tool should make associations visible and comparable while discouraging simplistic causal readings.

## 2. Challenges in assessing school-level performance

| Challenge | Explanation |
|---|---|
| Single-metric bias | Mean examination scores capture only part of school quality and are affected by intake (prior attainment, socio-economic background) that schools do not control. |
| Aggregation | School means hide within-school variation; small schools have noisier means. |
| Comparability over time | Examination difficulty, scales and policy change across years. **[Requires verification]** Kenya's transition to the Competency-Based Curriculum (CBC) has changed the structure of national assessments. Real longitudinal comparisons must account for this. |
| Relative vs absolute standards | "Underperformance" needs an explicit definition (an absolute threshold or a relative cohort position); each answers a different question. |
| Confounding | **[Design reasoning]** Better-resourced schools often also serve advantaged communities, so a correlation between resources and scores is not evidence of a causal effect. Predictive accuracy and causal explanation are different goals that need different designs (Shmueli, 2010). |

## 3. Data-related challenges

- **[Established]** Data quality is multi-dimensional (accuracy, completeness, consistency, timeliness, interpretability) and determines whether data is fit for use (Wang & Strong, 1996).
- **[Established]** Missing data can bias analyses unless its mechanism (MCAR/MAR/MNAR) is considered (Rubin, 1976; Little & Rubin, 2019).
- **[Design reasoning]** Typical problems in administrative school datasets include inconsistent category labels, duplicated submissions, totals that do not equal their parts, unit errors in financial fields and stale derived ratios. The synthetic raw dataset reproduces 32 such issue types so that the system's handling can be demonstrated and tested ([DATASET_QUALITY_REPORT.md](../../dataset/documentation/DATASET_QUALITY_REPORT.md)).
- **[Established]** In repeated-measures data (the same school across years), naive random splitting lets information about a school leak between training and test sets. This inflates performance estimates (Kaufman et al., 2012; Roberts et al., 2017).

## 4. Limitations of conventional allocation decision-making

**[Design reasoning]** In the absence of integrated tools, decisions may rely on:

- manual spreadsheet consolidation, which is slow, error-prone and hard to audit;
- formula-based allocations that use a few indicators (for example, enrollment-based capitation) and may not reveal multi-dimensional deprivation;
- ad-hoc judgement and advocacy, which can be inconsistent and difficult to justify.

**[Requires verification]** How allocation is actually performed by specific Kenyan agencies (for example, capitation formulas or teacher deployment procedures) must be described from official documents if referenced in the report.

## 5. Potential contribution of data science

| Capability | Contribution |
|---|---|
| Systematic validation and cleaning | Detects errors before they distort results, and records the decisions taken. |
| EDA and disparity metrics | Makes the distribution of resources visible by group and location. |
| Statistical association | Quantifies the direction and strength of resource–performance relationships, with uncertainty. |
| Reproducibility | Versioned datasets and logged pipelines allow results to be re-run and audited. |

## 6. Potential contribution of predictive analytics

- **Linear Regression** provides interpretable estimates of how predicted mean scores change with each indicator, holding the others constant. This is useful for *explaining patterns* and benchmarking schools against their predicted level.
- **Logistic Regression** provides estimated probabilities of underperformance (their calibration is checked during evaluation), supporting a ranked list for *further investigation*. Thresholds can be tuned to favour recall, so fewer at-risk schools are missed.
- Both are simple, well understood and explainable (Hosmer, Lemeshow & Sturdivant, 2013; James et al., 2021). This suits an accountability-sensitive public-sector context.

## 7. Role of the proposed system

The system operationalises a rigorous, transparent workflow (validation → cleaning → EDA → feature engineering → modelling → evaluation → reporting). It presents its outputs together with data-quality context, model limitations and uncertainty.

## 8. Why a decision-support tool and not an automatic allocation system

1. **Correlation is not causation.** Model coefficients describe associations in observational data. Allocating resources by them assumes causal effects that have not been established.
2. **Omitted factors.** Intake characteristics, leadership quality and community context are mostly absent from school-level resource data. In the synthetic generator, a latent "school quality" factor deliberately drives part of the score but is not exported, to mirror this reality.
3. **Error costs are asymmetric and value-laden.** Choosing between false negatives (missed schools) and false positives (unnecessary reviews) is a policy decision, not a technical one.
4. **Feedback and bias risks.** Predictive models used in education can perform differently for different groups (Baker & Hawn, 2022). **[Design reasoning]** Automated allocation driven by past performance could also entrench disadvantage, for example if low scores led to reduced support.
5. **Accountability and legitimacy.** Public resource decisions require human accountability, consultation and appeal.

The system therefore produces **flags, probabilities, comparisons and explanations** for human review. Its interface states that outputs are advisory (see [SECURITY_PRIVACY_AND_ETHICS.md](../09_security/SECURITY_PRIVACY_AND_ETHICS.md)).

## References

- Baker, R. S., & Hawn, A. (2022). Algorithmic bias in education. *International Journal of Artificial Intelligence in Education, 32*(4), 1052–1092. https://doi.org/10.1007/s40593-021-00285-9
- Duflo, E., Dupas, P., & Kremer, M. (2015). School governance, teacher incentives, and pupil–teacher ratios: Experimental evidence from Kenyan primary schools. *Journal of Public Economics, 123*, 92–110. https://doi.org/10.1016/j.jpubeco.2014.11.008
- Glewwe, P., Hanushek, E. A., Humpage, S., & Ravina, R. (2013). School resources and educational outcomes in developing countries: A review of the literature from 1990 to 2010. In P. Glewwe (Ed.), *Education policy in developing countries* (pp. 13–64). University of Chicago Press.
- Glewwe, P., Kremer, M., & Moulin, S. (2009). Many children left behind? Textbooks and test scores in Kenya. *American Economic Journal: Applied Economics, 1*(1), 112–135. https://doi.org/10.1257/app.1.1.112
- Hanushek, E. A. (1997). Assessing the effects of school resources on student performance: An update. *Educational Evaluation and Policy Analysis, 19*(2), 141–164. https://doi.org/10.3102/01623737019002141
- Hanushek, E. A. (2003). The failure of input-based schooling policies. *The Economic Journal, 113*(485), F64–F98. https://doi.org/10.1111/1468-0297.00099
- Hedges, L. V., Laine, R. D., & Greenwald, R. (1994). An exchange: Part I: Does money matter? A meta-analysis of studies of the effects of differential school inputs on student outcomes. *Educational Researcher, 23*(3), 5–14. https://doi.org/10.3102/0013189X023003005
- Hosmer, D. W., Jr., Lemeshow, S., & Sturdivant, R. X. (2013). *Applied logistic regression* (3rd ed.). Wiley.
- James, G., Witten, D., Hastie, T., & Tibshirani, R. (2021). *An introduction to statistical learning: With applications in R* (2nd ed.). Springer. https://doi.org/10.1007/978-1-0716-1418-1
- Kaufman, S., Rosset, S., Perlich, C., & Stitelman, O. (2012). Leakage in data mining: Formulation, detection, and avoidance. *ACM Transactions on Knowledge Discovery from Data, 6*(4), Article 15. https://doi.org/10.1145/2382577.2382579
- Little, R. J. A., & Rubin, D. B. (2019). *Statistical analysis with missing data* (3rd ed.). Wiley.
- Roberts, D. R., Bahn, V., Ciuti, S., Boyce, M. S., Elith, J., Guillera-Arroita, G., Hauenstein, S., Lahoz-Monfort, J. J., Schröder, B., Thuiller, W., Warton, D. I., Wintle, B. A., Hartig, F., & Dormann, C. F. (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography, 40*(8), 913–929. https://doi.org/10.1111/ecog.02881
- Rubin, D. B. (1976). Inference and missing data. *Biometrika, 63*(3), 581–592.
- Shmueli, G. (2010). To explain or to predict? *Statistical Science, 25*(3), 289–310. https://doi.org/10.1214/10-STS330
- UNESCO. (2016). *Education 2030: Incheon Declaration and Framework for Action for the implementation of Sustainable Development Goal 4* (ED-2016/WS/28). UNESCO.
- United Nations General Assembly. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development* (A/RES/70/1). United Nations.
- Wang, R. Y., & Strong, D. M. (1996). Beyond accuracy: What data quality means to data consumers. *Journal of Management Information Systems, 12*(4), 5–33. https://doi.org/10.1080/07421222.1996.11518099

> Bibliographic details and the claims above were verified on 2026-12-03 against publisher, Crossref and catalogue records (abstract level). See [REFERENCES.md](../../docs/REFERENCES.md) for the verification register.
