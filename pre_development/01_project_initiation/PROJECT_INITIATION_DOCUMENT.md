# Project Initiation Document (PID)

**Project title:** School-Level Performance and Resource Allocation Analytics System
**Project type:** Final-year Computer Science project (Software Engineering + Data Science)
**SDLC phase:** Pre-development (initiation, research, requirements, design, dataset preparation)
**Document status:** v1.1, approved baseline
**Approval:** the project supervisor approved the project scope, objectives, requirements, synthetic-dataset approach and underperformance definition. The approval was recorded in this repository on 2026-12-03 on the author's instruction. File the supervisor's written confirmation (e-mail or signed form) with the project records; no signature is reproduced here.

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-12-03 | Pre-development baseline submitted for review |
| 1.1 | 2026-12-03 | Supervisor approval recorded; references verified; assumption A3 updated |

---

## 1. Project background

Education systems allocate scarce resources, such as teachers, classrooms, textbooks, infrastructure and funding, across many schools. How these resources are distributed affects whether learners have equitable opportunities to learn. United Nations Sustainable Development Goal 4 (SDG 4) commits countries to "ensure inclusive and equitable quality education" (United Nations, 2015). Several of its global indicators are school-level resource measures. Examples include indicator 4.a.1, the proportion of schools offering basic services by type of service (electricity, internet and computers for pedagogical purposes, adapted infrastructure for learners with disabilities, basic drinking water, single-sex basic sanitation and basic handwashing facilities), and indicator 4.c.1, the proportion of teachers with the minimum required qualifications, which is measured as the share of teachers who have received at least the minimum organised teacher training required nationally (UNESCO Institute for Statistics, n.d.-a, n.d.-b).

School-level administrative data, such as enrollment, staffing, facilities, finance and examination results, is routinely collected in many countries. Turning such data into actionable insight is hard. Data is often incomplete or inconsistent, analysis is done manually in spreadsheets, and the relationship between resources and outcomes is complex and confounded. The research literature on whether, and which, school resources are associated with learning outcomes is extensive and mixed (e.g., Hanushek, 1997; Hedges et al., 1994; Glewwe et al., 2013). That mix is itself an argument for careful, transparent and reproducible analysis rather than simple rules of thumb.

This project builds a web-based decision-support platform. It guides a user through the complete analytical workflow on school-level data: upload, validation, cleaning, exploratory analysis, feature engineering, Linear Regression for performance prediction, Logistic Regression for underperformance risk classification, school comparison and reporting.

## 2. Problem statement

Education stakeholders who must prioritise support for schools often lack a tool that:

1. assesses the **quality** of school-level datasets before they are used;
2. describes **disparities** in resources across schools, locations and school categories;
3. quantifies the **statistical association** between resources and examination performance;
4. **flags schools** that may be at risk of underperformance, with probabilities and explanations rather than opaque labels; and
5. does so **reproducibly**, with an audit trail of every cleaning and modelling decision.

Without such a tool, analysis is manual, slow, difficult to reproduce, and vulnerable to undetected data errors that can distort conclusions.

## 3. Proposed solution

A modular web application (Next.js/React front end, FastAPI/Python back end, PostgreSQL metadata store, pandas/scikit-learn analytics) that implements a guided pipeline:

```
Upload → Validate → Clean → Explore (EDA) → Engineer features → Train models → Evaluate
       → Predict scores → Classify risk → Compare schools → Report
```

Every stage records what was done (dataset versions, cleaning logs, model configurations, metrics), so that an analysis can be repeated and audited. Outputs are framed as **evidence for human decision-makers**. The system never automatically allocates funding, teachers or rankings.

A **synthetic** dataset of 100,000 school-year records (Kenyan county geography, generated values) supports development, testing and demonstration. It contains documented, intentional data-quality problems.

## 4. Project justification (summary)

See [PROJECT_JUSTIFICATION.md](PROJECT_JUSTIFICATION.md) for the full argument. In brief, the project:

- addresses an SDG 4 equity problem;
- integrates Software Engineering (a full SDLC, layered architecture, testing) with Data Science (data quality, EDA, regression, classification, evaluation);
- uses mature open-source technology; and
- is scoped to be completed by one student within an academic year.

## 5. Purpose

To design, build and evaluate a decision-support system that makes a rigorous school-level analytics workflow accessible to non-programmers. The system must be transparent about data quality, model uncertainty and the limits of correlational evidence.

## 6. Objectives

**General objective.** To develop a web-based analytics system that analyses school-level resource and performance data, identifies resource disparities, predicts mean examination performance with Linear Regression and classifies schools at risk of underperformance with Logistic Regression, to support evidence-based educational resource planning.

**Specific objectives** (full form and measures in [RESEARCH_QUESTIONS_AND_OBJECTIVES.md](../02_research/RESEARCH_QUESTIONS_AND_OBJECTIVES.md)):

| ID | Specific objective |
|---|---|
| SO1 | To review literature on school resources, educational performance analytics and predictive modelling in education, and derive a conceptual framework. |
| SO2 | To prepare and document a school-level dataset, and to design validation and cleaning procedures that detect and resolve data-quality problems with a full audit trail. |
| SO3 | To analyse resource disparities and resource–performance associations through exploratory and statistical analysis. |
| SO4 | To develop and evaluate a Linear Regression model that predicts school mean examination score (MAE, RMSE, R² under group-aware validation). |
| SO5 | To develop and evaluate a Logistic Regression model that classifies schools at risk of underperformance (recall, precision, F1, ROC-AUC, confusion matrix). |
| SO6 | To design, implement and test a web-based decision-support system that integrates SO2–SO5 with school comparison and reporting. |

## 7. Scope

**In scope**

- School-level (aggregate) data only. One record represents one school in one academic year.
- CSV upload, schema validation, data-quality profiling, interactive and logged cleaning, and dataset versioning.
- Descriptive statistics, visual EDA, correlation analysis, and group and geographic comparisons.
- Feature engineering of documented resource indicators.
- Linear Regression and Logistic Regression with group-aware or temporal validation, baselines and standard metrics.
- Single-school and batch prediction, risk classification with probabilities, and school comparison.
- PDF and CSV reports for data quality, models and comparisons.
- Role-based access (Analyst, Viewer, Administrator) and an audit log.
- A synthetic dataset with its documentation, generator and validator.

**Out of scope**

- Individual learner records or any personally identifiable learner data.
- Automatic allocation of funds, teachers or materials, and official school rankings.
- Causal inference claims (for example, "adding a teacher raises scores by X").
- Advanced ML models (tree ensembles, neural networks) beyond optional comparison baselines.
- Integration with live government information systems, or acquisition of real national data during this phase.
- Mobile native applications, multi-tenancy and production-scale high availability.

## 8. Stakeholders

See [STAKEHOLDER_ANALYSIS.md](STAKEHOLDER_ANALYSIS.md). Primary users are education data analysts and planning officers. Secondary users are school administrators and decision-makers who view reports. The academic supervisor and examiners are project-governance stakeholders.

## 9. Expected benefits

| Benefit | For whom |
|---|---|
| Faster, repeatable data-quality assessment and cleaning with an audit trail | Analysts |
| Clear visual evidence of resource disparities by location and school category | Planners, administrators |
| Transparent risk flags with probabilities and contributing indicators, to prioritise *investigation* | Planning officers |
| A reusable, documented analytical workflow and dataset for teaching and research | Researchers, students |
| A demonstrable, end-to-end, tested software product | Student, supervisor, examiners |

## 10. Constraints

- **Time:** one academic year, part-time alongside coursework (see [PROJECT_TIMELINE.md](../03_feasibility/PROJECT_TIMELINE.md)).
- **People:** one developer, with supervisor guidance.
- **Budget:** student budget; free or open-source tools and free hosting tiers are preferred.
- **Data:** real school-level microdata may be unavailable or restricted, so a synthetic dataset is used for development.
- **Ethics:** institutional ethics requirements apply if any real data is later obtained.
- **Hardware:** a standard laptop. The pipeline must handle about 100k rows comfortably in memory.

## 11. Assumptions

| ID | Assumption | Consequence if false |
|---|---|---|
| A1 | Users can supply school-level data as CSV in (or mappable to) the documented schema. | A column-mapping step becomes a requirement. |
| A2 | Resource indicators are recorded before examinations in the same year (annual census timing). | Same-year resource features would leak future information; the feature timing must be redefined. |
| A3 | Synthetic data is acceptable for development, experimentation and demonstration (**confirmed: approved by the supervisor**). Any real-data use remains subject to approval. | — (confirmed). If real data is later pursued, data access and ethics approval move onto the critical path. |
| A4 | Linear and Logistic Regression are sufficient for the project's explanatory and predictive aims. | Additional models are added only as comparison baselines. |
| A5 | Free hosting tiers are adequate for a demonstration deployment. | Local or containerised demonstration is used instead. |

## 12. Risks (summary)

Top risks are: data availability and realism, data leakage in evaluation, scope creep, integration complexity, and over-interpretation of correlational results. The full register is in [PROJECT_RISK_REGISTER.md](../11_project_management/PROJECT_RISK_REGISTER.md).

## 13. Success criteria

| ID | Criterion | Measure |
|---|---|---|
| SC1 | Functional completeness | All "Must" functional requirements in the SRS are implemented and pass acceptance tests. |
| SC2 | Data-quality capability | On the synthetic raw file, the system detects each injected issue category (32 types) and restores canonical values for the cleanable categories. This is verified against the reference dataset. |
| SC3 | Model validity | Models are evaluated with group-aware or temporal splits and beat naive baselines; no target-derived feature is used. |
| SC4 | Performance | Validation and profiling of a 100k-row file complete within the SRS limits (NFR-PERF). |
| SC5 | Usability | SUS score ≥ 68 from at least 5 test users. |
| SC6 | Academic | The report meets university guidelines and all objectives are traceable to evidence (RTM). |

## 14. SDG alignment

| SDG 4 target / indicator | Project contribution |
|---|---|
| 4.1 Quality primary and secondary outcomes | Analyses school mean examination performance and flags risk of underperformance. |
| 4.5 Equity / eliminate disparities | Disparity analysis by county, region, urban/rural location, ownership and gender enrollment. |
| 4.a / 4.a.1 Education facilities (electricity, internet, computers, water, sanitation) | Infrastructure variables and the infrastructure score mirror these facility dimensions. |
| 4.c / 4.c.1 Qualified teachers | Trained-teacher ratio and pupil–teacher ratio analysis. |

The project *supports evidence-based planning* towards these targets. It does not measure national progress, because its demonstration data is synthetic.

## References

- Glewwe, P., Hanushek, E. A., Humpage, S., & Ravina, R. (2013). School resources and educational outcomes in developing countries: A review of the literature from 1990 to 2010. In P. Glewwe (Ed.), *Education policy in developing countries* (pp. 13–64). University of Chicago Press.
- Hanushek, E. A. (1997). Assessing the effects of school resources on student performance: An update. *Educational Evaluation and Policy Analysis, 19*(2), 141–164. https://doi.org/10.3102/01623737019002141
- Hedges, L. V., Laine, R. D., & Greenwald, R. (1994). An exchange: Part I: Does money matter? A meta-analysis of studies of the effects of differential school inputs on student outcomes. *Educational Researcher, 23*(3), 5–14. https://doi.org/10.3102/0013189X023003005
- UNESCO Institute for Statistics. (n.d.-a). *Proportion of schools offering basic services, by type of service* [SDG indicator 4.a.1]. Retrieved December 3, 2026, from https://uis.unesco.org/node/3297506
- UNESCO Institute for Statistics. (n.d.-b). *Proportion of teachers with the minimum required qualifications, by education level* [SDG indicator 4.c.1]. Retrieved December 3, 2026, from https://uis.unesco.org/node/3297543
- United Nations General Assembly. (2015). *Transforming our world: The 2030 Agenda for Sustainable Development* (A/RES/70/1). United Nations.

> Verified on 2026-12-03 against publisher, Crossref and catalogue records. See the verification register in [REFERENCES.md](../../docs/REFERENCES.md).
