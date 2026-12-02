# Feature Engineering Plan

**Timing assumption (A2 in the PID).** Resource indicators come from an annual school census taken **before** examinations. Features computed from them are therefore available at prediction time. Any feature failing this assumption is flagged.

## 1. Core features

| Feature | Formula | Relevance | Interpretability | Limitations | Leakage risk | Available at prediction time? |
|---|---|---|---|---|---|---|
| `pupil_teacher_ratio` (PTR) | total_enrollment / total_teachers | Teacher supply; SDG 4 monitoring commonly reports PTR | High: "learners per teacher" | Headcount ignores part-time staff and subject specialisation; skewed, so consider log(PTR) | None | ✔ |
| `textbook_to_pupil_ratio` (TPR) | (maths + English + science textbooks) / (3 × enrollment) | Learning-material access | High: 1.0 = one book per learner per core subject | Ignores book condition and use; saturating effect, so consider min(TPR, 1.2) | None | ✔ |
| `pupils_per_classroom` (PPC) | total_enrollment / total_classrooms | Crowding / physical capacity | High | Shift systems are not captured | None | ✔ |
| `funding_per_pupil` | annual_school_budget / total_enrollment | Financial resources | Medium: dominated by ownership (fees) | Nominal KES (5% annual growth in the synthetic data), so compare within years or deflate; heavy skew, so use log | None (budget set at the start of the year) | ✔ |
| `log_funding_per_pupil` | ln(funding_per_pupil) | Reduces skew | Medium (proportional interpretation) | — | None | ✔ |
| `trained_teacher_ratio` | trained_teachers / total_teachers | Teacher qualification (cf. SDG 4.c.1) | High | Qualification ≠ effectiveness | None | ✔ |
| `infrastructure_score` | 25·good_classroom_share + 15·electricity + 15·water_weight + 15·sanitation_adequacy + 10·library + 10·laboratory + 5·internet + 5·computer_lab | One interpretable infrastructure index (SDG 4.a.1 dimensions) | High, if the weights are shown | **Weights are analytical assumptions**, so run a sensitivity analysis (equal weights; PCA first component) | None | ✔ |
| `resource_availability_score` | 25·[min(1, 40/PTR) + min(1, TPR) + min(1, 45/PPC) + trained_ratio] | Overall adequacy for disparity reporting | High | Benchmarks are synthetic; capping hides differences above the benchmark | None | ✔ |

## 2. Additional justified features

| Feature | Formula | Justification | Leakage / caveat |
|---|---|---|---|
| `log_enrollment` | ln(total_enrollment) | Size effects; reduces skew | None |
| `female_share` | female / total | Gender composition (equity analysis) | None |
| `special_needs_share` | special_needs / total | Inclusion and need | Missing 5%, so impute + indicator |
| `degree_share` | teachers_with_degree / total_teachers | Qualification depth | None |
| `good_classroom_share` | classrooms_in_good_condition / total_classrooms | Separates condition from capacity | Component of the infrastructure score, so do not use both in one model |
| `pupils_per_computer` | enrollment / max(computer_count, 1); flag schools with 0 computers | ICT access | Zero handling documented |
| `sanitation_adequacy` | min(1, 30·sanitation / enrollment) | WASH | Synthetic benchmark of 30 |
| `infrastructure_budget_share`, `materials_budget_share` | component / budget | Allocation priorities | Missing 3%, so impute |
| `is_new_school` | 1 if no previous-year record | Explains structural missingness | None |
| `enrollment_growth_rate` | % change vs the previous year | Demand pressure | NaN for new schools, so impute 0 + indicator |
| `years_observed` | count of prior records for the school | Data history | Only in Q-B |
| `remoteness_ordinal` | Urban centre 3, Peri-urban 2, Rural 1, Remote rural 0 | Ordered geography | Collinear with urban_rural, so use one |
| `previous_year_mean_score` | lag of the target | Performance persistence | **Q-B only**; excluded from Q-A (see the ML preparation plan) |

## 3. Features explicitly excluded

| Column | Reason |
|---|---|
| `mean_exam_score`, `performance_category`, `underperformance_status` | Targets or target-derived (leakage) |
| `school_id`, `record_id`, `school_name`, `record_provenance` | Identifiers or constant |
| `untrained_teachers`, `classrooms_needing_repair`, `total_textbooks` | Exact linear redundancy |
| `resource_adequacy_indicator` | A band of a feature; redundant |
| `annual_resource_expenditure` | Recorded at year end (timing); include only in a sensitivity analysis |
| `sub_county` | Very high cardinality, synthetic labels |

## 4. Implementation rules (for the future feature module)
1. Every feature is defined in the **feature registry** with: name, formula, inputs, unit, timing, leakage flag and version.
2. Zero or invalid denominators produce **NaN plus a warning count**, never ±∞.
3. Feature computation is a pure function `f(df) -> Series`, unit-tested against the reference dataset (tolerance 0.01).
4. Changing a weight or benchmark creates a **new definition version**. Existing models keep the version they used.

## 5. Sensitivity analyses planned
- Infrastructure score: documented weights vs equal weights vs the first principal component. Compare the correlation with the score and the model metrics.
- PTR linear vs log(PTR); TPR raw vs capped.
- Funding per pupil within ownership groups vs pooled.
