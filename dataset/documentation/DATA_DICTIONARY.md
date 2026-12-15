# Data Dictionary — School-Level Performance and Resource Allocation Dataset

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**
> It is not Kenyan government, ministry, county, school or examination data.

Schema version: `1.0.0` · Record granularity: **one school in one academic year** · Primary key: `school_id` + `academic_year` · Columns: **61**

This file is generated from `dataset/scripts/schema_definition.py` (the same specification used by the generator and validator). Edit the specification, not this file.

## Legend

| Term | Meaning |
|---|---|
| Origin | `original` = simulated directly; `derived` = computed from other columns; `identifier`; `target` |
| Model use | `feature` = candidate predictor; `conditional` = only for some research questions; `exclude`; `target` |
| Leakage risk | `high` = derived from / equal to a target; `low` = timing or design caveat; `none` |

## Summary table

| # | Variable | Category | Type | Unit | Origin | Model use | Leakage |
|---|---|---|---|---|---|---|---|
| 1 | `record_id` | Identification | string | — | identifier | exclude | none |
| 2 | `record_provenance` | Identification | category | — | identifier | exclude | none |
| 3 | `school_id` | Identification | string | — | identifier | exclude | none |
| 4 | `school_name` | Identification | string | — | identifier | exclude | none |
| 5 | `academic_year` | Identification | integer | year | identifier | conditional | none |
| 6 | `education_level` | Identification | category | — | original | feature | none |
| 7 | `school_type` | Identification | category | — | original | feature | none |
| 8 | `school_ownership` | Identification | category | — | original | feature | none |
| 9 | `county` | Geography | category | — | original | feature | none |
| 10 | `sub_county` | Geography | category | — | original | feature | none |
| 11 | `region` | Geography | category | — | original | feature | none |
| 12 | `geographical_location` | Geography | category | — | original | feature | none |
| 13 | `urban_rural` | Geography | category | — | original | feature | none |
| 14 | `total_enrollment` | Enrollment | integer | learners | original | feature | none |
| 15 | `male_enrollment` | Enrollment | integer | learners | original | feature | none |
| 16 | `female_enrollment` | Enrollment | integer | learners | original | feature | none |
| 17 | `enrollment_growth_rate` | Enrollment | float | % | derived | feature | none |
| 18 | `students_with_special_needs` | Enrollment | integer | learners | original | feature | none |
| 19 | `total_teachers` | Teaching resources | integer | teachers | original | feature | none |
| 20 | `trained_teachers` | Teaching resources | integer | teachers | original | feature | none |
| 21 | `untrained_teachers` | Teaching resources | integer | teachers | derived | exclude | none |
| 22 | `teachers_with_degree` | Teaching resources | integer | teachers | original | feature | none |
| 23 | `teacher_experience_average` | Teaching resources | float | years | original | feature | none |
| 24 | `teacher_availability` | Teaching resources | float | % | original | feature | none |
| 25 | `total_classrooms` | Infrastructure | integer | classrooms | original | feature | none |
| 26 | `classrooms_in_good_condition` | Infrastructure | integer | classrooms | original | feature | none |
| 27 | `classrooms_needing_repair` | Infrastructure | integer | classrooms | derived | exclude | none |
| 28 | `school_building_condition` | Infrastructure | category | — | original | feature | none |
| 29 | `laboratory_available` | Infrastructure | category | — | original | feature | none |
| 30 | `laboratory_count` | Infrastructure | integer | laboratories | original | feature | none |
| 31 | `library_available` | Infrastructure | category | — | original | feature | none |
| 32 | `library_access` | Infrastructure | category | — | original | feature | none |
| 33 | `electricity_available` | Infrastructure | category | — | original | feature | none |
| 34 | `internet_available` | Infrastructure | category | — | original | feature | none |
| 35 | `computer_count` | Infrastructure | integer | computers | original | feature | none |
| 36 | `computer_lab_available` | Infrastructure | category | — | original | feature | none |
| 37 | `sanitation_facilities` | Infrastructure | integer | units | original | feature | none |
| 38 | `water_access` | Infrastructure | category | — | original | feature | none |
| 39 | `total_textbooks` | Learning materials | integer | books | derived | exclude | none |
| 40 | `textbooks_mathematics` | Learning materials | integer | books | original | feature | none |
| 41 | `textbooks_english` | Learning materials | integer | books | original | feature | none |
| 42 | `textbooks_science` | Learning materials | integer | books | original | feature | none |
| 43 | `textbooks_other_subjects` | Learning materials | integer | books | original | feature | none |
| 44 | `learning_materials_availability` | Learning materials | category | — | original | feature | none |
| 45 | `funding_source_category` | Finance | category | — | original | feature | none |
| 46 | `annual_school_budget` | Finance | float | KES | original | feature | none |
| 47 | `annual_resource_expenditure` | Finance | float | KES | original | conditional | low |
| 48 | `infrastructure_budget` | Finance | float | KES | original | feature | none |
| 49 | `learning_materials_budget` | Finance | float | KES | original | feature | none |
| 50 | `pupil_teacher_ratio` | Derived indicators | float | learners per teacher | derived | feature | none |
| 51 | `textbook_to_pupil_ratio` | Derived indicators | float | books per learner per subject | derived | feature | none |
| 52 | `pupils_per_classroom` | Derived indicators | float | learners per classroom | derived | feature | none |
| 53 | `funding_per_pupil` | Derived indicators | float | KES per learner | derived | feature | none |
| 54 | `trained_teacher_ratio` | Derived indicators | float | proportion | derived | feature | none |
| 55 | `infrastructure_score` | Derived indicators | float | score (0-100) | derived | feature | none |
| 56 | `resource_availability_score` | Derived indicators | float | score (0-100) | derived | feature | none |
| 57 | `resource_adequacy_indicator` | Derived indicators | category | — | derived | exclude | none |
| 58 | `previous_year_mean_score` | Academic performance | float | score (0-100) | original | conditional | low |
| 59 | `mean_exam_score` | Academic performance | float | score (0-100) | target | target | high |
| 60 | `performance_category` | Academic performance | category | — | derived | exclude | high |
| 61 | `underperformance_status` | Classification target | integer | — | target | target | high |

## Variable details

### Identification

#### `record_id`

| Attribute | Value |
|---|---|
| Description | Unique identifier of one school-year record in the generated reference data. |
| Data type | string |
| Unit | — |
| Possible values | — |
| Expected range | — |
| Nullable | No |
| Validation rules | Unique in the reference dataset; Exact-duplicate rows in the raw file repeat the record_id |
| Source / generation method | Synthetic. Sequential counter after sorting by school_id and academic_year. |
| Analytical relevance | Audit trail and verification of cleaning results. |
| Cleaning considerations | Repeated record_id values identify duplicate rows. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Use only for traceability (joining raw rows to the reference/injection log). Never a feature. |

#### `record_provenance`

| Attribute | Value |
|---|---|
| Description | Constant provenance marker declaring every row synthetic. |
| Data type | category |
| Unit | — |
| Possible values | SYNTHETIC |
| Expected range | — |
| Nullable | No |
| Validation rules | Must equal 'SYNTHETIC' |
| Source / generation method | Synthetic. Constant. |
| Analytical relevance | Ethical labelling of synthetic data. |
| Cleaning considerations | None expected. |
| Feature engineering | None (zero variance). |
| Model suitability | exclude (leakage risk: none). Keep in every derived file so synthetic data cannot be mistaken for real data. |

#### `school_id`

| Attribute | Value |
|---|---|
| Description | Stable synthetic school identifier, constant across academic years. |
| Data type | string |
| Unit | — |
| Possible values | — |
| Expected range | — |
| Nullable | No |
| Validation rules | Format SCH-NNNNNN; (school_id, academic_year) must be unique after de-duplication; Static school attributes (education_level, county, ownership) should be constant per school_id |
| Source / generation method | Synthetic. Sequential SCH-000001 ... assigned to each simulated school. |
| Analytical relevance | Links repeated school-year observations; prevents school-level leakage when splitting. |
| Cleaning considerations | Raw file contains missing IDs and format variants (lower case, missing hyphen, unpadded, padding spaces). Normalise with a regex; rows with an unrecoverable ID can be re-linked via school_name + county or quarantined. |
| Feature engineering | None. Using the ID as a feature would memorise schools. |
| Model suitability | exclude (leakage risk: none). Group key for GroupKFold / group-based train-test splitting. Do not use as a predictor. |

#### `school_name`

| Attribute | Value |
|---|---|
| Description | Synthetic school name built from invented syllables; any resemblance to a real school is coincidental. |
| Data type | string |
| Unit | — |
| Possible values | — |
| Expected range | — |
| Nullable | No |
| Validation rules | Non-empty; Constant per school_id |
| Source / generation method | Synthetic. Random invented word + optional suffix + level + 'School'. |
| Analytical relevance | Human-readable labels in comparisons and reports. |
| Cleaning considerations | Raw file has case changes, trailing spaces and doubled spaces; trim and title-case. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Display only. |

#### `academic_year`

| Attribute | Value |
|---|---|
| Description | Academic (calendar) year of the observation. |
| Data type | integer |
| Unit | year |
| Possible values | — |
| Expected range | 2015 to 2024 |
| Nullable | No |
| Validation rules | Integer between 2015 and 2024 |
| Source / generation method | Synthetic. Each school observed from its opening year (2015 for ~80% of schools) to 2024. |
| Analytical relevance | Time dimension of the school-year panel. |
| Cleaning considerations | Raw file contains '2019/2020', '2019.0', 'FY2019', quoted and padded years; extract the first 4-digit year. |
| Feature engineering | Can derive years_since_first_observation. |
| Model suitability | conditional (leakage risk: none). Use for temporal splits and trend analysis. May be included as a numeric trend term; never one-hot encode for forecasting unseen years. |

#### `education_level`

| Attribute | Value |
|---|---|
| Description | Level of education offered by the school. |
| Data type | category |
| Unit | — |
| Possible values | Primary, Secondary |
| Expected range | — |
| Nullable | No |
| Validation rules | One of allowed values; Constant per school_id |
| Source / generation method | Synthetic. 35% Secondary, 65% Primary. |
| Analytical relevance | Resource norms and cohort definitions differ by level. |
| Cleaning considerations | Variants such as 'primary', 'Pri.', 'Sec', 'Secondary School'. |
| Feature engineering | Interaction terms with resource ratios may be justified. |
| Model suitability | feature (leakage risk: none). One-hot encode; also used to define underperformance cohorts. |

#### `school_type`

| Attribute | Value |
|---|---|
| Description | Residential arrangement of the school. |
| Data type | category |
| Unit | — |
| Possible values | Day, Boarding, Day and Boarding |
| Expected range | — |
| Nullable | Yes — ~0.8% missing in raw file (MCAR). |
| Validation rules | One of allowed values |
| Source / generation method | Synthetic. Primary: 90% Day; Secondary: 50% Day, 30% Boarding, 20% Day and Boarding. |
| Analytical relevance | Boarding schools differ in resource profile. |
| Cleaning considerations | Variants 'day', 'Day School', 'BOARDING', 'Day & Boarding', 'Day/Boarding'. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). One-hot encode; impute 'Unknown' or mode within education_level. |

#### `school_ownership`

| Attribute | Value |
|---|---|
| Description | Ownership/management category. |
| Data type | category |
| Unit | — |
| Possible values | Public, Private |
| Expected range | — |
| Nullable | No |
| Validation rules | One of allowed values; Constant per school_id |
| Source / generation method | Synthetic. Private probability 12% rural / 32% urban. |
| Analytical relevance | Major source of funding disparity; key grouping for equity analysis. |
| Cleaning considerations | Variants 'public', ' Public', 'Pubic', 'Govt', 'Pvt', 'PRIVATE'. |
| Feature engineering | Consider analysing public schools separately for resource-allocation questions. |
| Model suitability | feature (leakage risk: none). One-hot encode. Note strong association with funding_per_pupil. |

### Geography

#### `county`

| Attribute | Value |
|---|---|
| Description | Kenyan county in which the school is (synthetically) located. |
| Data type | category |
| Unit | — |
| Possible values | 47 values (see dataset_schema.json) |
| Expected range | — |
| Nullable | Yes — ~0.4% missing in raw file. |
| Validation rules | One of the 47 county names; Must match region via COUNTY_REGION; sub_county must belong to county |
| Source / generation method | Synthetic. Sampled with seeded random (Dirichlet) weights — NOT real school counts per county. |
| Analytical relevance | Geographic disparity analysis. |
| Cleaning considerations | Raw file contains case/padding variants and alternative spellings (Muranga, Elgeyo Marakwet, Taita Taveta, Homabay, Nairobi City, ...). Map with a canonical lookup; missing county can be recovered from sub_county prefix. |
| Feature engineering | County-level aggregates (computed on training data only). |
| Model suitability | feature (leakage risk: none). Use for grouping/geographic comparison. As a model feature use target encoding inside CV folds or region instead (47 levels). |

#### `sub_county`

| Attribute | Value |
|---|---|
| Description | SYNTHETIC sub-county label of the form '<County> SC-NN'. Not a real administrative name. |
| Data type | category |
| Unit | — |
| Possible values | — |
| Expected range | — |
| Nullable | Yes — ~1% missing in raw file. |
| Validation rules | Must start with the canonical county name; Must be one of SUB_COUNTIES[county] |
| Source / generation method | Synthetic. Uniform among 3-8 synthetic labels per county. |
| Analytical relevance | Finer-grained disparity analysis. |
| Cleaning considerations | ~0.3% of raw rows carry a sub_county from a different county (logical inconsistency). |
| Feature engineering | None recommended. |
| Model suitability | feature (leakage risk: none). Use for drill-down. High cardinality: avoid one-hot in models. |

#### `region`

| Attribute | Value |
|---|---|
| Description | Former-province grouping of the county (analytical grouping only; provinces were replaced by counties in 2013). |
| Data type | category |
| Unit | — |
| Possible values | Central, Coast, Eastern, Nairobi, North Eastern, Nyanza, Rift Valley, Western |
| Expected range | — |
| Nullable | No |
| Validation rules | Must equal COUNTY_REGION[county] |
| Source / generation method | Synthetic. Deterministic lookup from county. |
| Analytical relevance | Regional comparisons. |
| Cleaning considerations | Case and padding variants in raw file. |
| Feature engineering | Preferred over county as a model feature. |
| Model suitability | feature (leakage risk: none). Low-cardinality geographic feature (8 levels); one-hot encode. |

#### `geographical_location`

| Attribute | Value |
|---|---|
| Description | Settlement type of the school's location. |
| Data type | category |
| Unit | — |
| Possible values | Urban centre, Peri-urban, Rural, Remote rural |
| Expected range | — |
| Nullable | No |
| Validation rules | Urban centre / Peri-urban imply urban_rural = Urban; Rural / Remote rural imply urban_rural = Rural |
| Source / generation method | Synthetic. Urban: 55% Urban centre, 45% Peri-urban; Rural: 75% Rural, 25% Remote rural. |
| Analytical relevance | Remoteness is associated with resource access. |
| Cleaning considerations | No injected issues; use to repair urban_rural. |
| Feature engineering | Ordinal remoteness index. |
| Model suitability | feature (leakage risk: none). One-hot encode (4 levels) or ordinal (Urban centre > Peri-urban > Rural > Remote rural). |

#### `urban_rural`

| Attribute | Value |
|---|---|
| Description | Binary urban/rural classification. |
| Data type | category |
| Unit | — |
| Possible values | Urban, Rural |
| Expected range | — |
| Nullable | Yes — ~0.6% missing in raw file. |
| Validation rules | Consistent with geographical_location |
| Source / generation method | Synthetic. Bernoulli with county-specific (seeded random) urbanisation probability. |
| Analytical relevance | Urban/rural disparity analysis. |
| Cleaning considerations | Variants 'urban', 'URBAN', 'Urb', 'Rural '; ~0.2% contradict geographical_location; missing values recoverable from geographical_location. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). Redundant with geographical_location; keep only one in linear models to avoid collinearity. |

### Enrollment

#### `total_enrollment`

| Attribute | Value |
|---|---|
| Description | Total number of enrolled learners (school-level aggregate). |
| Data type | integer |
| Unit | learners |
| Possible values | — |
| Expected range | 1 to 10000 |
| Nullable | Yes — ~0.3% missing in raw file. |
| Validation rules | > 0; = male_enrollment + female_enrollment |
| Source / generation method | Synthetic. Log-normal base by level, location and ownership; school-specific growth rate plus yearly noise. |
| Analytical relevance | Scale of the school; denominator of all per-pupil indicators. |
| Cleaning considerations | Raw file: negative values, 10x 'extra zero' errors, thousands separators ('1,050'), missing. |
| Feature engineering | log(total_enrollment) reduces skew. |
| Model suitability | feature (leakage risk: none). Core denominator for ratios. Investigate extreme values (10x data-entry errors). |

#### `male_enrollment`

| Attribute | Value |
|---|---|
| Description | Number of male learners. |
| Data type | integer |
| Unit | learners |
| Possible values | — |
| Expected range | 0 to 10000 |
| Nullable | No |
| Validation rules | male + female = total |
| Source / generation method | Synthetic. total - female_enrollment. |
| Analytical relevance | Gender parity (SDG 4.5). |
| Cleaning considerations | ~0.5% raw rows break the sum rule. |
| Feature engineering | female_share = female/total. |
| Model suitability | feature (leakage risk: none). Use via female_share if gender balance is analysed. |

#### `female_enrollment`

| Attribute | Value |
|---|---|
| Description | Number of female learners. |
| Data type | integer |
| Unit | learners |
| Possible values | — |
| Expected range | 0 to 10000 |
| Nullable | No |
| Validation rules | male + female = total |
| Source / generation method | Synthetic. Binomial(total, p) with p ~ Beta around 0.5. |
| Analytical relevance | Gender parity. |
| Cleaning considerations | Check against total. |
| Feature engineering | female_share. |
| Model suitability | feature (leakage risk: none). As above. |

#### `enrollment_growth_rate`

| Attribute | Value |
|---|---|
| Description | Percentage change in total enrollment relative to the previous academic year. |
| Data type | float |
| Unit | % |
| Possible values | — |
| Expected range | -90 to 500 |
| Nullable | Yes — Structurally missing in a school's opening year (no previous enrollment). |
| Validation rules | = 100*(enr_t - enr_{t-1})/enr_{t-1} |
| Source / generation method | Synthetic. Computed from simulated enrollment path. |
| Analytical relevance | Demand pressure on resources. |
| Cleaning considerations | Recompute after enrollment cleaning. |
| Feature engineering | Uses only past and current enrollment, no leakage. |
| Model suitability | feature (leakage risk: none). Feature with care; impute structural nulls with 0 plus an indicator 'is_new_school'. |

#### `students_with_special_needs`

| Attribute | Value |
|---|---|
| Description | Aggregate count of learners with identified special needs (no individual data). |
| Data type | integer |
| Unit | learners |
| Possible values | — |
| Expected range | 0 to 10000 |
| Nullable | Yes — ~5% missing in raw file (MCAR). |
| Validation rules | <= total_enrollment |
| Source / generation method | Synthetic. Binomial(total, p) with p ~ Beta(2, 80). |
| Analytical relevance | Inclusion (SDG 4.5). |
| Cleaning considerations | Missing values. |
| Feature engineering | special_needs_share = count/total. |
| Model suitability | feature (leakage risk: none). Feature as share of enrollment; impute median share. |

### Teaching resources

#### `total_teachers`

| Attribute | Value |
|---|---|
| Description | Number of teachers in post. |
| Data type | integer |
| Unit | teachers |
| Possible values | — |
| Expected range | 1 to 500 |
| Nullable | Yes — ~0.5% missing in raw file. |
| Validation rules | >= 1; = trained_teachers + untrained_teachers |
| Source / generation method | Synthetic. round(enrollment / school-year PTR), PTR depends on level, ownership and latent resource index. |
| Analytical relevance | Teacher supply is a central resource-allocation variable. |
| Cleaning considerations | Raw file: zero teachers (impossible), text tokens ('N/A', 'unknown'), missing. |
| Feature engineering | Feeds pupil_teacher_ratio. |
| Model suitability | feature (leakage risk: none). Component of pupil_teacher_ratio. |

#### `trained_teachers`

| Attribute | Value |
|---|---|
| Description | Teachers holding a recognised teaching qualification. |
| Data type | integer |
| Unit | teachers |
| Possible values | — |
| Expected range | 0 to 500 |
| Nullable | Yes — ~1% missing in raw file. |
| Validation rules | <= total_teachers |
| Source / generation method | Synthetic. Binomial(total_teachers, logistic(latent resource index)). |
| Analytical relevance | Teacher quality proxy. |
| Cleaning considerations | ~0.3% raw rows exceed total_teachers. |
| Feature engineering | trained_teacher_ratio. |
| Model suitability | feature (leakage risk: none). Use via trained_teacher_ratio. |

#### `untrained_teachers`

| Attribute | Value |
|---|---|
| Description | Teachers without a recognised teaching qualification. |
| Data type | integer |
| Unit | teachers |
| Possible values | — |
| Expected range | 0 to 500 |
| Nullable | No |
| Validation rules | = total_teachers - trained_teachers |
| Source / generation method | Synthetic. total - trained. |
| Analytical relevance | Descriptive. |
| Cleaning considerations | Recompute after cleaning. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Redundant (perfectly collinear with total and trained). Exclude from linear models. |

#### `teachers_with_degree`

| Attribute | Value |
|---|---|
| Description | Aggregate count of teachers holding a bachelor's degree or higher (qualification distribution). |
| Data type | integer |
| Unit | teachers |
| Possible values | — |
| Expected range | 0 to 500 |
| Nullable | Yes — ~3% missing in raw file. |
| Validation rules | <= trained_teachers |
| Source / generation method | Synthetic. Binomial(trained, p) with p higher for secondary schools. |
| Analytical relevance | Qualification profile. |
| Cleaning considerations | Missing values. |
| Feature engineering | degree_share. |
| Model suitability | feature (leakage risk: none). Use as share of total teachers. |

#### `teacher_experience_average`

| Attribute | Value |
|---|---|
| Description | Mean years of teaching experience of staff. |
| Data type | float |
| Unit | years |
| Possible values | — |
| Expected range | 0 to 40 |
| Nullable | Yes — ~4% missing (MCAR) in raw file. |
| Validation rules | 0 <= value <= 40 |
| Source / generation method | Synthetic. School-level normal draw + slow drift, clipped 1-30. |
| Analytical relevance | Teaching experience. |
| Cleaning considerations | Raw file: negative values, sentinel -999/9999, text tokens. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). Feature; impute median by education_level. |

#### `teacher_availability`

| Attribute | Value |
|---|---|
| Description | Average percentage of scheduled teaching days on which teachers were present. |
| Data type | float |
| Unit | % |
| Possible values | — |
| Expected range | 0 to 100 |
| Nullable | Yes — ~2% missing in raw file. |
| Validation rules | 0 <= value <= 100 |
| Source / generation method | Synthetic. 100 * logistic(2.6 + 0.4*resource index + noise). |
| Analytical relevance | Effective teacher time, distinct from headcount. |
| Cleaning considerations | Raw file: values > 100, '%' suffix strings. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). Feature. |

### Infrastructure

#### `total_classrooms`

| Attribute | Value |
|---|---|
| Description | Number of classrooms in use. |
| Data type | integer |
| Unit | classrooms |
| Possible values | — |
| Expected range | 1 to 300 |
| Nullable | Yes — ~0.8% missing in raw file. |
| Validation rules | >= 1; = classrooms_in_good_condition + classrooms_needing_repair |
| Source / generation method | Synthetic. round(enrollment / pupils-per-classroom target). |
| Analytical relevance | Physical capacity. |
| Cleaning considerations | Missing values. |
| Feature engineering | pupils_per_classroom. |
| Model suitability | feature (leakage risk: none). Component of pupils_per_classroom. |

#### `classrooms_in_good_condition`

| Attribute | Value |
|---|---|
| Description | Classrooms assessed as in good condition. |
| Data type | integer |
| Unit | classrooms |
| Possible values | — |
| Expected range | 0 to 300 |
| Nullable | No |
| Validation rules | <= total_classrooms |
| Source / generation method | Synthetic. Binomial(total_classrooms, logistic(resource index)). |
| Analytical relevance | Infrastructure quality. |
| Cleaning considerations | ~0.3% raw rows exceed total_classrooms. |
| Feature engineering | good_classroom_share. |
| Model suitability | feature (leakage risk: none). Use via good-classroom share (inside infrastructure_score). |

#### `classrooms_needing_repair`

| Attribute | Value |
|---|---|
| Description | Classrooms needing repair. |
| Data type | integer |
| Unit | classrooms |
| Possible values | — |
| Expected range | 0 to 300 |
| Nullable | No |
| Validation rules | = total_classrooms - classrooms_in_good_condition |
| Source / generation method | Synthetic. total - good. |
| Analytical relevance | Maintenance backlog. |
| Cleaning considerations | Recompute. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Redundant with the two columns above. |

#### `school_building_condition`

| Attribute | Value |
|---|---|
| Description | Overall building condition rating. |
| Data type | category |
| Unit | — |
| Possible values | Good, Fair, Poor |
| Expected range | — |
| Nullable | Yes — ~1.5% missing in raw file. |
| Validation rules | One of allowed values |
| Source / generation method | Synthetic. Thresholds on good-classroom share plus assessment noise. |
| Analytical relevance | Infrastructure quality. |
| Cleaning considerations | Case/padding variants. |
| Feature engineering | Ordinal encoding. |
| Model suitability | feature (leakage risk: none). Ordinal encode Poor=0, Fair=1, Good=2. |

#### `laboratory_available`

| Attribute | Value |
|---|---|
| Description | Whether the school has at least one science laboratory. |
| Data type | category |
| Unit | — |
| Possible values | Yes, No |
| Expected range | — |
| Nullable | No |
| Validation rules | 'No' implies laboratory_count = 0; 'Yes' implies laboratory_count >= 1 |
| Source / generation method | Synthetic. Bernoulli; much more likely for secondary schools. |
| Analytical relevance | Practical science provision. |
| Cleaning considerations | Binary flags are stored canonically as 'Yes'/'No'. The raw file contains variants (Y/N, 1/0, True/False, mixed case, padding) that must be mapped back to Yes/No. ~0.3% rows say 'No' while count > 0. |
| Feature engineering | Part of infrastructure_score. |
| Model suitability | feature (leakage risk: none). Binary encode. |

#### `laboratory_count`

| Attribute | Value |
|---|---|
| Description | Number of science laboratories. |
| Data type | integer |
| Unit | laboratories |
| Possible values | — |
| Expected range | 0 to 20 |
| Nullable | No |
| Validation rules | Consistent with laboratory_available |
| Source / generation method | Synthetic. 0 if no lab, else 1 + Poisson. |
| Analytical relevance | Science capacity. |
| Cleaning considerations | See flag. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). Feature or use the flag only. |

#### `library_available`

| Attribute | Value |
|---|---|
| Description | Whether the school has a library. |
| Data type | category |
| Unit | — |
| Possible values | Yes, No |
| Expected range | — |
| Nullable | No |
| Validation rules | 'No' implies library_access = 'No library' |
| Source / generation method | Synthetic. Bernoulli(logistic). |
| Analytical relevance | Learning resources. |
| Cleaning considerations | Binary flags are stored canonically as 'Yes'/'No'. The raw file contains variants (Y/N, 1/0, True/False, mixed case, padding) that must be mapped back to Yes/No. |
| Feature engineering | Part of infrastructure_score. |
| Model suitability | feature (leakage risk: none). Binary encode. |

#### `library_access`

| Attribute | Value |
|---|---|
| Description | Level of learner access to library resources. |
| Data type | category |
| Unit | — |
| Possible values | No library, Limited, Full |
| Expected range | — |
| Nullable | Yes — ~1% missing in raw file. |
| Validation rules | 'No library' iff library_available = 'No' |
| Source / generation method | Synthetic. No library without a library; Full/Limited by logistic draw. |
| Analytical relevance | Effective library use. |
| Cleaning considerations | ~0.2% rows show access without a library; case variants. |
| Feature engineering | Ordinal encoding. |
| Model suitability | feature (leakage risk: none). Ordinal encode. |

#### `electricity_available`

| Attribute | Value |
|---|---|
| Description | Whether the school has electricity (grid or off-grid). |
| Data type | category |
| Unit | — |
| Possible values | Yes, No |
| Expected range | — |
| Nullable | No |
| Validation rules | 'No' implies internet_available = 'No'; 'No' implies computer_lab_available = 'No' |
| Source / generation method | Synthetic. Bernoulli(logistic of resource index, urban, remoteness). |
| Analytical relevance | Enabler of ICT and extended study. |
| Cleaning considerations | Binary flags are stored canonically as 'Yes'/'No'. The raw file contains variants (Y/N, 1/0, True/False, mixed case, padding) that must be mapped back to Yes/No. ~0.2% rows have internet but no electricity. |
| Feature engineering | Part of infrastructure_score. |
| Model suitability | feature (leakage risk: none). Binary encode. |

#### `internet_available`

| Attribute | Value |
|---|---|
| Description | Whether the school has internet connectivity. |
| Data type | category |
| Unit | — |
| Possible values | Yes, No |
| Expected range | — |
| Nullable | No |
| Validation rules | 'Yes' requires electricity_available = 'Yes' |
| Source / generation method | Synthetic. Bernoulli only where electricity exists. |
| Analytical relevance | Digital access. |
| Cleaning considerations | Binary flags are stored canonically as 'Yes'/'No'. The raw file contains variants (Y/N, 1/0, True/False, mixed case, padding) that must be mapped back to Yes/No. |
| Feature engineering | Part of infrastructure_score. |
| Model suitability | feature (leakage risk: none). Binary encode. |

#### `computer_count`

| Attribute | Value |
|---|---|
| Description | Number of working computers for learners. |
| Data type | integer |
| Unit | computers |
| Possible values | — |
| Expected range | 0 to 1000 |
| Nullable | Yes — ~3% missing in raw file. |
| Validation rules | >= 0; >= 1 when computer_lab_available = 'Yes' |
| Source / generation method | Synthetic. Poisson(enrollment/80 * exp(0.7*resource index)) when electricity exists. |
| Analytical relevance | ICT provision. |
| Cleaning considerations | Sentinel -999/9999, text tokens, ~0.15% zero despite computer lab. |
| Feature engineering | pupils_per_computer (guard zero division). |
| Model suitability | feature (leakage risk: none). Feature (log1p) or per-pupil ratio. |

#### `computer_lab_available`

| Attribute | Value |
|---|---|
| Description | Whether the school has a computer laboratory. |
| Data type | category |
| Unit | — |
| Possible values | Yes, No |
| Expected range | — |
| Nullable | No |
| Validation rules | 'Yes' requires computer_count >= 1 and electricity |
| Source / generation method | Synthetic. Yes when >= 10 computers and electricity (85% probability). |
| Analytical relevance | ICT provision. |
| Cleaning considerations | Binary flags are stored canonically as 'Yes'/'No'. The raw file contains variants (Y/N, 1/0, True/False, mixed case, padding) that must be mapped back to Yes/No. |
| Feature engineering | Part of infrastructure_score. |
| Model suitability | feature (leakage risk: none). Binary encode. |

#### `sanitation_facilities`

| Attribute | Value |
|---|---|
| Description | Number of usable toilet/latrine units. |
| Data type | integer |
| Unit | units |
| Possible values | — |
| Expected range | 0 to 1000 |
| Nullable | Yes — ~1.5% missing in raw file. |
| Validation rules | >= 0 |
| Source / generation method | Synthetic. round(enrollment / pupils-per-unit), pupils-per-unit depends on resource index. |
| Analytical relevance | WASH conditions. |
| Cleaning considerations | Sentinels, text tokens, missing. |
| Feature engineering | sanitation adequacy. |
| Model suitability | feature (leakage risk: none). Use via pupils-per-unit adequacy (inside infrastructure_score). |

#### `water_access`

| Attribute | Value |
|---|---|
| Description | Main source of water at the school. |
| Data type | category |
| Unit | — |
| Possible values | Piped, Borehole, Rainwater harvesting, Water vendor, No source |
| Expected range | — |
| Nullable | Yes — ~2% missing in raw file. |
| Validation rules | One of allowed values |
| Source / generation method | Synthetic. Ordinal latent (resource index + urban + noise) cut into categories. |
| Analytical relevance | WASH. |
| Cleaning considerations | Variants 'piped', 'Piped water', 'Bore hole', 'Rain water', 'No access', 'none'. Note: the canonical label is 'No source' (not 'None', which pandas reads as missing). |
| Feature engineering | Weight in infrastructure_score. |
| Model suitability | feature (leakage risk: none). One-hot or weighted (see infrastructure_score). |

### Learning materials

#### `total_textbooks`

| Attribute | Value |
|---|---|
| Description | Total textbooks held (sum of the four subject columns). |
| Data type | integer |
| Unit | books |
| Possible values | — |
| Expected range | 0 to 200000 |
| Nullable | No |
| Validation rules | = mathematics + english + science + other |
| Source / generation method | Synthetic. Sum of subject counts. |
| Analytical relevance | Descriptive. |
| Cleaning considerations | ~0.4% raw rows do not equal the sum; recompute. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Redundant; use textbook_to_pupil_ratio. |

#### `textbooks_mathematics`

| Attribute | Value |
|---|---|
| Description | Mathematics textbooks. |
| Data type | integer |
| Unit | books |
| Possible values | — |
| Expected range | 0 to 50000 |
| Nullable | No |
| Validation rules | >= 0 |
| Source / generation method | Synthetic. enrollment * school-year core textbook ratio * subject noise. |
| Analytical relevance | Core materials. |
| Cleaning considerations | Rare 20x spikes (outliers). |
| Feature engineering | Per-pupil ratio. |
| Model suitability | feature (leakage risk: none). Component of textbook_to_pupil_ratio. |

#### `textbooks_english`

| Attribute | Value |
|---|---|
| Description | English textbooks. |
| Data type | integer |
| Unit | books |
| Possible values | — |
| Expected range | 0 to 50000 |
| Nullable | No |
| Validation rules | >= 0 |
| Source / generation method | Synthetic. As above. |
| Analytical relevance | Core materials. |
| Cleaning considerations | Text tokens. |
| Feature engineering | Per-pupil ratio. |
| Model suitability | feature (leakage risk: none). As above. |

#### `textbooks_science`

| Attribute | Value |
|---|---|
| Description | Science textbooks. |
| Data type | integer |
| Unit | books |
| Possible values | — |
| Expected range | 0 to 50000 |
| Nullable | Yes — ~2% missing in raw file. |
| Validation rules | >= 0 |
| Source / generation method | Synthetic. As above. |
| Analytical relevance | Core materials. |
| Cleaning considerations | Missing values. |
| Feature engineering | Per-pupil ratio. |
| Model suitability | feature (leakage risk: none). As above. |

#### `textbooks_other_subjects`

| Attribute | Value |
|---|---|
| Description | Textbooks for all other subjects combined. |
| Data type | integer |
| Unit | books |
| Possible values | — |
| Expected range | 0 to 150000 |
| Nullable | Yes — ~2.5% missing in raw file. |
| Validation rules | >= 0 |
| Source / generation method | Synthetic. enrollment * ratio * number of other subjects. |
| Analytical relevance | Breadth of materials. |
| Cleaning considerations | Missing values. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). Descriptive. |

#### `learning_materials_availability`

| Attribute | Value |
|---|---|
| Description | Self-reported adequacy of learning materials. |
| Data type | category |
| Unit | — |
| Possible values | Adequate, Partially adequate, Inadequate |
| Expected range | — |
| Nullable | No |
| Validation rules | One of allowed values |
| Source / generation method | Synthetic. Thresholds on textbook_to_pupil_ratio plus reporting noise. |
| Analytical relevance | Perceived adequacy. |
| Cleaning considerations | Variants 'adequate', 'Partially Adequate', 'partial', 'INADEQUATE'. |
| Feature engineering | Ordinal. |
| Model suitability | feature (leakage risk: none). Ordinal encode. |

### Finance

#### `funding_source_category`

| Attribute | Value |
|---|---|
| Description | Principal funding source. |
| Data type | category |
| Unit | — |
| Possible values | Government, Government and community, Donor supported, Fees, Fees and sponsorship |
| Expected range | — |
| Nullable | No |
| Validation rules | Public schools are expected to have a Government/Donor category (warning-level rule) |
| Source / generation method | Synthetic. Public: Government 60%, Government and community 35%, Donor supported 5%; Private: Fees 80%, Fees and sponsorship 20%. |
| Analytical relevance | Funding structure. |
| Cleaning considerations | Variants 'government', 'Govt', 'FEES'. |
| Feature engineering | None. |
| Model suitability | feature (leakage risk: none). One-hot encode; collinear with ownership. |

#### `annual_school_budget`

| Attribute | Value |
|---|---|
| Description | Total annual school budget (SYNTHETIC values, nominal). |
| Data type | float |
| Unit | KES |
| Possible values | — |
| Expected range | 1 to 10000000000.0 |
| Nullable | Yes — ~2% missing; Missing At Random — 3x more likely for private schools. |
| Validation rules | > 0; >= annual_resource_expenditure; >= infrastructure_budget + learning_materials_budget |
| Source / generation method | Synthetic. enrollment * synthetic per-pupil amount (by level/ownership) * exp(resource index + noise) * 5% nominal annual growth. |
| Analytical relevance | Financial resources. |
| Cleaning considerations | Raw: '1,234,500', 'KES 1234500', 1000x unit errors (both directions), text tokens. |
| Feature engineering | funding_per_pupil; deflate by year if comparing across years. |
| Model suitability | feature (leakage risk: none). Use via funding_per_pupil; log-transform. |

#### `annual_resource_expenditure`

| Attribute | Value |
|---|---|
| Description | Annual expenditure on resources (SYNTHETIC). |
| Data type | float |
| Unit | KES |
| Possible values | — |
| Expected range | 0 to 10000000000.0 |
| Nullable | Yes — ~2.5% missing. |
| Validation rules | <= annual_school_budget |
| Source / generation method | Synthetic. budget * Uniform(0.78, 0.99). |
| Analytical relevance | Budget execution. |
| Cleaning considerations | ~0.3% raw rows exceed the budget. |
| Feature engineering | execution_rate = expenditure / budget. |
| Model suitability | conditional (leakage risk: low). Recorded at year end; exclude when predicting the same year's results at the start of the year. |

#### `infrastructure_budget`

| Attribute | Value |
|---|---|
| Description | Budget allocated to infrastructure (SYNTHETIC). |
| Data type | float |
| Unit | KES |
| Possible values | — |
| Expected range | 0 to 10000000000.0 |
| Nullable | Yes — ~3% missing. |
| Validation rules | <= annual_school_budget |
| Source / generation method | Synthetic. budget * clip(N(0.12, 0.05), 0.02, 0.30). |
| Analytical relevance | Allocation priorities. |
| Cleaning considerations | Missing values. |
| Feature engineering | infrastructure_budget_share. |
| Model suitability | feature (leakage risk: none). Use as share of budget. |

#### `learning_materials_budget`

| Attribute | Value |
|---|---|
| Description | Budget allocated to learning materials (SYNTHETIC). |
| Data type | float |
| Unit | KES |
| Possible values | — |
| Expected range | 0 to 10000000000.0 |
| Nullable | Yes — ~3% missing. |
| Validation rules | <= annual_school_budget |
| Source / generation method | Synthetic. budget * clip(N(0.10, 0.04), 0.02, 0.25). |
| Analytical relevance | Allocation priorities. |
| Cleaning considerations | Missing values. |
| Feature engineering | learning_materials_budget_share. |
| Model suitability | feature (leakage risk: none). Use as share of budget. |

### Derived indicators

#### `pupil_teacher_ratio`

| Attribute | Value |
|---|---|
| Description | total_enrollment / total_teachers. |
| Data type | float |
| Unit | learners per teacher |
| Possible values | — |
| Expected range | 0.5 to 300 |
| Nullable | Yes — ~1.5% missing in raw file. |
| Validation rules | = total_enrollment / total_teachers (tolerance 0.01) |
| Source / generation method | Synthetic. Exact formula on the reference data. |
| Analytical relevance | Primary teacher-supply indicator. |
| Cleaning considerations | Raw: stale values (~0.5%), 'inf' where teachers = 0, missing. |
| Feature engineering | log transform; benchmark 40 used in resource_availability_score. |
| Model suitability | feature (leakage risk: none). Recompute from cleaned components rather than trusting the supplied value. |

#### `textbook_to_pupil_ratio`

| Attribute | Value |
|---|---|
| Description | (textbooks_mathematics + textbooks_english + textbooks_science) / (3 * total_enrollment): core-subject books per learner per subject. |
| Data type | float |
| Unit | books per learner per subject |
| Possible values | — |
| Expected range | 0 to 10 |
| Nullable | No |
| Validation rules | Recomputable from components |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Learning-material availability; 1.0 = one book per learner per core subject. |
| Cleaning considerations | ~0.1% invalid (negative or > 10) values in raw file. |
| Feature engineering | Cap at 1.5 or use min(ratio, 1) for adequacy. |
| Model suitability | feature (leakage risk: none). Recompute after cleaning. |

#### `pupils_per_classroom`

| Attribute | Value |
|---|---|
| Description | total_enrollment / total_classrooms. |
| Data type | float |
| Unit | learners per classroom |
| Possible values | — |
| Expected range | 0.5 to 500 |
| Nullable | No |
| Validation rules | Recomputable from components |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Crowding. |
| Cleaning considerations | Recompute. |
| Feature engineering | Benchmark 45 used in resource_availability_score. |
| Model suitability | feature (leakage risk: none). Recompute after cleaning. |

#### `funding_per_pupil`

| Attribute | Value |
|---|---|
| Description | annual_school_budget / total_enrollment. |
| Data type | float |
| Unit | KES per learner |
| Possible values | — |
| Expected range | 0 to 10000000.0 |
| Nullable | Yes — Missing where the budget is missing. |
| Validation rules | = annual_school_budget / total_enrollment |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Financial equity indicator. |
| Cleaning considerations | ~0.4% inconsistent values in raw file; recompute. |
| Feature engineering | log(funding_per_pupil). |
| Model suitability | feature (leakage risk: none). Log-transform; dominated by ownership — consider within-ownership standardisation. |

#### `trained_teacher_ratio`

| Attribute | Value |
|---|---|
| Description | trained_teachers / total_teachers. |
| Data type | float |
| Unit | proportion |
| Possible values | — |
| Expected range | 0 to 1 |
| Nullable | No |
| Validation rules | 0 <= value <= 1 |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Teacher quality proxy. |
| Cleaning considerations | Recompute. |
| Feature engineering | Component of resource_availability_score. |
| Model suitability | feature (leakage risk: none). Recompute after cleaning. |

#### `infrastructure_score`

| Attribute | Value |
|---|---|
| Description | Composite 0-100: 25*good_classroom_share + 15*electricity + 15*water_weight + 15*min(1, 30*sanitation/enrollment) + 10*library + 10*laboratory + 5*internet + 5*computer_lab. |
| Data type | float |
| Unit | score (0-100) |
| Possible values | — |
| Expected range | 0 to 100 |
| Nullable | Yes — ~1% missing in raw file. |
| Validation rules | 0 <= value <= 100; Recomputable from components |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Single interpretable infrastructure indicator. |
| Cleaning considerations | ~0.1% values > 100 in raw file. |
| Feature engineering | Weights are analytical assumptions; test sensitivity. |
| Model suitability | feature (leakage risk: none). Recompute from cleaned components. Avoid entering it together with all its components in one linear model. |

#### `resource_availability_score`

| Attribute | Value |
|---|---|
| Description | Composite 0-100: 25*min(1, 40/PTR) + 25*min(1, textbook_to_pupil_ratio) + 25*min(1, 45/pupils_per_classroom) + 25*trained_teacher_ratio. |
| Data type | float |
| Unit | score (0-100) |
| Possible values | — |
| Expected range | 0 to 100 |
| Nullable | No |
| Validation rules | 0 <= value <= 100 |
| Source / generation method | Synthetic. Exact formula. |
| Analytical relevance | Overall resource adequacy for disparity analysis. |
| Cleaning considerations | Recompute. |
| Feature engineering | Benchmarks are synthetic analytical assumptions. |
| Model suitability | feature (leakage risk: none). Use either the composite or its components in a given model, not both. |

#### `resource_adequacy_indicator`

| Attribute | Value |
|---|---|
| Description | Band of resource_availability_score: Adequate (>= 85), Moderate (70-84.99), Inadequate (< 70). Bands are synthetic analytical cut-offs chosen from the score distribution, not official norms. |
| Data type | category |
| Unit | — |
| Possible values | Adequate, Moderate, Inadequate |
| Expected range | — |
| Nullable | No |
| Validation rules | Consistent with resource_availability_score |
| Source / generation method | Synthetic. Fixed thresholds. |
| Analytical relevance | Communicates resource gaps to non-technical users. |
| Cleaning considerations | Case variants. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: none). Reporting/disparity label; redundant with the score in models. |

### Academic performance

#### `previous_year_mean_score`

| Attribute | Value |
|---|---|
| Description | mean_exam_score of the same school in the previous academic year. |
| Data type | float |
| Unit | score (0-100) |
| Possible values | — |
| Expected range | 0 to 100 |
| Nullable | Yes — Structurally missing in a school's opening year; ~1% additional MCAR missing in raw file. |
| Validation rules | Equals the previous year's mean_exam_score for the same school (reference data) |
| Source / generation method | Synthetic. Lag of the simulated score (including an unobserved 2014 pre-period). |
| Analytical relevance | Performance persistence; strong predictor. |
| Cleaning considerations | Do not fill with the current score. |
| Feature engineering | Lag feature. |
| Model suitability | conditional (leakage risk: low). Legitimate for forecasting already-observed schools (temporal split). Exclude when the research question is generalisation to unseen schools or purely resource-based explanation. |

#### `mean_exam_score`

| Attribute | Value |
|---|---|
| Description | SYNTHETIC standardised mean examination score on a 0-100 scale. Not equivalent to any national examination grading system. |
| Data type | float |
| Unit | score (0-100) |
| Possible values | — |
| Expected range | 0 to 100 |
| Nullable | Yes — ~1.5% missing in raw file (target missing). |
| Validation rules | 0 <= value <= 100 |
| Source / generation method | Synthetic. Linear-plus-nonlinear function of resources, latent unobserved school quality, county effect, AR(1) school shocks and noise. |
| Analytical relevance | Outcome of interest. |
| Cleaning considerations | Raw: out-of-range values, '%' suffix strings, missing. |
| Feature engineering | Never derive predictors from it. |
| Model suitability | target (leakage risk: high). Linear Regression target. Rows with a missing target are excluded from supervised training (not imputed). |

#### `performance_category`

| Attribute | Value |
|---|---|
| Description | Band of mean_exam_score: Excellent (>= 70), Good (55-69.99), Average (40-54.99), Below average (< 40). |
| Data type | category |
| Unit | — |
| Possible values | Excellent, Good, Average, Below average |
| Expected range | — |
| Nullable | Yes — Missing when mean_exam_score is missing. |
| Validation rules | Consistent with mean_exam_score |
| Source / generation method | Synthetic. Fixed bands on the score. |
| Analytical relevance | Reporting. |
| Cleaning considerations | Case variants. |
| Feature engineering | None. |
| Model suitability | exclude (leakage risk: high). Descriptive only. NEVER a predictor (direct function of the target). |

### Classification target

#### `underperformance_status`

| Attribute | Value |
|---|---|
| Description | 1 if mean_exam_score is below the 25th percentile of its (academic_year, education_level) cohort, else 0. A SYNTHETIC analytical definition, not an official designation. |
| Data type | integer |
| Unit | — |
| Possible values | 0, 1 |
| Expected range | — |
| Nullable | Yes — Missing when mean_exam_score is missing. |
| Validation rules | Consistent with the cohort 25th percentile of mean_exam_score |
| Source / generation method | Synthetic. Cohort percentile rule applied to reference scores before any modelling. |
| Analytical relevance | Identifies schools for further investigation. |
| Cleaning considerations | Raw: 'Yes'/'No', '1.0', 'TRUE' variants. |
| Feature engineering | None. |
| Model suitability | target (leakage risk: high). Logistic Regression target. Never use mean_exam_score, performance_category or this column as inputs when predicting it. |

## Geography reference

| Region (former province) | Counties |
|---|---|
| Central | Nyandarua, Nyeri, Kirinyaga, Murang'a, Kiambu |
| Coast | Mombasa, Kwale, Kilifi, Tana River, Lamu, Taita-Taveta |
| Eastern | Marsabit, Isiolo, Meru, Tharaka-Nithi, Embu, Kitui, Machakos, Makueni |
| Nairobi | Nairobi |
| North Eastern | Garissa, Wajir, Mandera |
| Nyanza | Siaya, Kisumu, Homa Bay, Migori, Kisii, Nyamira |
| Rift Valley | Turkana, West Pokot, Samburu, Trans Nzoia, Uasin Gishu, Elgeyo-Marakwet, Nandi, Baringo, Laikipia, Nakuru, Narok, Kajiado, Kericho, Bomet |
| Western | Kakamega, Vihiga, Bungoma, Busia |

Sub-county labels follow the synthetic pattern `<County> SC-NN` (3–8 per county). They are not real sub-county names and must not be presented as such.
