# Dataset Quality Report

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**

Figures come from `validate_dataset.py` (see [validation_report.md](../validation/validation_report.md)) and direct inspection of the generated files.

## 1. Dataset size and structure

| | Raw | Reference |
|---|---|---|
| File | `raw/school_performance_resource_allocation_raw.csv` | `reference/school_performance_resource_allocation_reference.csv` |
| Rows × columns | 101,000 × 61 | 100,000 × 61 |
| Size on disk | ≈ 39.5 MB | ≈ 39.4 MB |
| Schools | 11,577 distinct raw ID strings (format variants inflate this) | 11,081 |
| Years | 2015–2024 (plus 605 non-standard year strings) | 2015–2024 |
| Purpose | Analyse, validate and clean (**the working dataset**) | Ground truth for verification only |

Column groups: identification and geography (13), enrollment (5), teaching resources (6), infrastructure (14), learning materials (6), finance (5), derived indicators (8), performance (3), target (1). Full list: [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

## 2. Reference dataset quality (expected: clean)

All **43 checks PASS**: schema, types, ranges, categories, identifiers, 17 logical rules, 10 derived-value formulas, panel consistency, lag consistency and label rule.

The only missing values are **structural**: `enrollment_growth_rate` and `previous_year_mean_score` are blank in the opening year of the 2,199 school-years belonging to newly opened schools (4,398 cells, 0.07%).

## 3. Raw dataset quality

### 3.1 Missing values (empty cells; 56,590 = 0.92% of cells; 31 columns affected)

| Column | Missing | % |
|---|---|---|
| students_with_special_needs | 5,059 | 5.01 |
| teacher_experience_average | 4,043 | 4.00 |
| previous_year_mean_score | 3,227 | 3.20 (≈ 2.2% structural + 1% injected) |
| learning_materials_budget / infrastructure_budget / computer_count / teachers_with_degree | ≈ 3,030 each | 3.00 |
| annual_resource_expenditure | 2,536 | 2.51 |
| textbooks_other_subjects | 2,522 | 2.50 |
| enrollment_growth_rate | 2,221 | 2.20 (structural) |
| annual_school_budget | 2,026 | 2.01 (MAR: higher for private schools) |
| water_access, textbooks_science, teacher_availability | ≈ 2,020 each | 2.00 |
| mean_exam_score, performance_category, underperformance_status | 1,517 each | 1.50 (same rows) |
| pupil_teacher_ratio, school_building_condition, sanitation_facilities | ≈ 1,518 each | 1.50 |
| trained_teachers, library_access, infrastructure_score, sub_county | ≈ 1,010 each | 1.00 |
| total_classrooms, school_type, urban_rural, total_teachers, county, total_enrollment, school_id | 808 → 202 | 0.80 → 0.20 |

**Note on pandas defaults.** `pd.read_csv` with default settings also converts the text tokens "N/A", "n/a" and "nil" to NaN, giving 56,984 NaNs rather than 56,590. The difference consists of injected tokens. Analysts should be aware that default NA parsing silently "fixes" some type problems.

### 3.2 Duplicates
| Type | Count |
|---|---|
| Exact duplicate rows | 800 |
| Duplicate `(school_id, academic_year)` keys | 998 (1,000 inserted duplicates; the 2 not counted belong to records whose `school_id` is blank, so they cannot be keyed) |
| Repeated `record_id` | 1,000 |
| Conflicting duplicates (same record, different `total_teachers`) | 200 |

### 3.3 Type inconsistencies (non-parseable values in numeric columns)
`annual_school_budget` 3,231 · `total_enrollment` 1,010 · `teacher_availability` 1,010 · `underperformance_status` 677 · `academic_year` 338 · `sanitation_facilities` 302 · `computer_count` 301 · `mean_exam_score` 300 · `textbooks_english` 203 · `teacher_experience_average` 202 · `total_teachers` 201.

### 3.4 Categorical inconsistencies
47,488 non-canonical values across 18 categorical columns. 26,992 (57%) are fixable by trimming and case-folding alone. The remainder require a mapping table (abbreviations "Govt", "Pvt", "Sec"; misspellings "Pubic", "Kakamenga"; binary codes "Y", "1", "true"; alternative county spellings).

### 3.5 Invalid, impossible and out-of-range values
| Column | Out of schema range |
|---|---|
| teacher_experience_average | 153 (negatives and sentinels) |
| textbook_to_pupil_ratio | 102 |
| computer_count | 102 · sanitation_facilities 101 (sentinels −999/9999) |
| teacher_availability | 101 (> 100%) |
| mean_exam_score | 100 (< 0 or > 100) · infrastructure_score 100 (> 100) |
| total_teachers / pupil_teacher_ratio | 80 each (zero teachers → "inf" ratio) |
| total_enrollment | 62 (negative) |
| annual_school_budget | 31 (÷1000 unit errors below the minimum plausible value) |

### 3.6 Outliers
- **Injected error outliers:** 120 × 10 enrollment, 160 budget unit errors (×1000 or ÷1000), 50 × 20 maths-textbook spikes.
- **Legitimate extreme values** also exist, because enrollment, budgets and funding per pupil are right-skewed. In the *clean* reference data the 1.5×IQR rule flags 4,888 enrollment values, 8,836 budget values and 7,830 funding-per-pupil values. **IQR flags are prompts for review, not errors.** Investigate within groups (level × ownership) and on a log scale. Do not delete automatically.

### 3.7 Logical inconsistencies (detected rows; injected count in brackets)
| Rule | Detected |
|---|---|
| male + female = total | 668 [500] (also triggered by the 10× enrollment errors) |
| trained ≤ total teachers | 425 [300] (also triggered by zero-teacher rows) |
| good classrooms ≤ total | 299 [300] |
| laboratory flag vs count | 301 [300] |
| library "No" implies access "No library" | 193 [200] |
| internet requires electricity | 193 [200] |
| computer lab requires computers | 148 [150] |
| total textbooks = sum | 432 [400] |
| expenditure ≤ budget | 363 [300] (+ ÷1000 budget errors) |
| urban/rural vs location | 206 [200] |
| sub-county ∈ county | 291 [300] |
| static attributes constant per school | violated in 1,828–2,753 schools (driven by categorical variants) |

Small shortfalls (for example 193 vs 200) occur where another column of the same row was blanked or turned into a variant, which makes the rule non-evaluable. This is a realistic interaction.

### 3.8 Derived-value inconsistencies
Recomputing from components flags: PTR 857, funding per pupil 703, infrastructure score 874, resource availability score 759, trained ratio 576, textbook ratio 315, pupils per classroom 172. These counts exceed the direct injections (stale values, invalid ratios) because corrupting a component (for example, zero teachers or a flipped flag) invalidates the stored derived value. **Recommendation:** always recompute derived indicators after cleaning components.

## 4. Recommended cleaning operations (in order)

| # | Operation | Rationale |
|---|---|---|
| 1 | Preserve the raw file; work on a copy or a new version | Auditability |
| 2 | Normalise `academic_year` (extract the first 4-digit year) and `school_id` (regex `(\d+)` → `SCH-{:06d}`; trim, upper case) | Keys must be clean before de-duplication |
| 3 | Remove exact duplicates. Resolve key conflicts by keeping the copy that is consistent with its component totals (`total_teachers = trained_teachers + untrained_teachers`), then the most complete copy; log the rule and the discarded values. **Do not rely on "keep first"**: the inserted conflicting copy comes first in 102 of the 200 conflicting groups | Avoid double counting without keeping the wrong value |
| 4 | Parse numerics: strip "KES", "%", thousands separators; convert tokens and sentinels (−999/9999) to NaN | Correct types |
| 5 | Standardise categories with a mapping table; normalise Yes/No | Consistent grouping |
| 6 | Repair geography: recover a missing county from the sub-county prefix; recover urban/rural from geographical_location; flag sub-county/county conflicts | Uses redundant information |
| 7 | Set impossible values to NaN (negative counts, zero teachers, scores outside 0–100, availability > 100) | Do not guess corrections |
| 8 | Review outliers: ×10, ×1000 and ÷1000 patterns (compare with the school's other years); correct when the pattern is unambiguous, otherwise NaN with a note | Panel context makes errors identifiable |
| 9 | Resolve logical conflicts: recompute totals and derived ratios from components; NaN the conflicting flag where it cannot be determined | Internal consistency |
| 10 | Make static attributes consistent per school (modal value across years) | Panel integrity |
| 11 | Handle missing values: impute *features* (median within level × ownership, plus a missing indicator) inside the ML pipeline; **exclude** rows with a missing target from supervised training | Leakage-safe; target not fabricated |
| 12 | Recompute all derived indicators and the cohort label after cleaning; re-validate | Final consistency |

Use the reference dataset and the injection log **only after cleaning**, to measure cleaning accuracy (for example, the percentage of injected cells restored to the reference value).

## 5. Suitability for data science analysis

| Criterion | Assessment |
|---|---|
| Size | 100k records and 11k schools: enough for stable CV estimates and subgroup analysis |
| Cleaning demonstration | 32 issue types with exact ground truth |
| EDA | Rich categorical structure (level, ownership, region, county, location) and skewed and bounded numerics |
| Regression | Preliminary verification model: Linear Regression R² 0.64 (5-fold GroupKFold mean) vs a mean baseline of 0.00. Realistic non-linearities and confounding for residual analysis |
| Classification | Preliminary verification model: Logistic Regression ROC-AUC 0.89, recall 0.81 (balanced weights, threshold 0.5), vs majority accuracy 0.75. Classes are not separable |
| Leakage traps for teaching | `performance_category` (target band), `previous_year_mean_score` (lag), repeated schools, and composite-plus-component collinearity |
| Limitation | Synthetic. Results demonstrate methods, not facts about Kenyan schools. The preliminary model results reflect the generator's parameters (its noise was set so the data is learnable but not trivially so); they are not research findings. |
| Integrity | The raw file, the reference file and the injection log are mutually consistent: 31 of 31 checks in [dataset_integrity_report.md](../validation/dataset_integrity_report.md) |
