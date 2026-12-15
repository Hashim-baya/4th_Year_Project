# Dataset Generation Report

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**
> No value describes a real Kenyan school, budget, examination result or official standard. County and former-province names are real geographic labels. Sub-county labels, school names and all numbers are synthetic.

## 1. Summary

| Item | Value |
|---|---|
| Generator | `dataset/scripts/generate_dataset.py` (+ `schema_definition.py`) |
| Random seed | **20251203** (default; `--seed` to change) |
| Record granularity | **One school in one academic year** (school-year observation) |
| Primary key | `school_id` + `academic_year` |
| Years | 2015–2024 (plus an unexported 2014 pre-period used for lags) |
| Reference dataset | **100,000 rows × 61 columns**, 11,081 schools |
| Raw dataset | **101,000 rows × 61 columns** (100,000 + 800 exact + 200 conflicting duplicates) |
| Injected data-quality issues | **114,740** cells/rows across **32 issue types** (logged individually) |
| Runtime | ≈ 15 s (Python 3.15, NumPy 2.5, pandas 3.1) |
| Reproducibility | Verified: two runs with the default seed produced byte-identical raw, reference and log files (MD5 `d0c9e67b…`, `8e4e90a1…`, `29d003ca…`) |

## 2. Why school-year records?

The project analyses **schools**, not pupils. Repeating each school across up to ten academic years reaches about 100k records while keeping school-level semantics, and supports trend and forecasting analyses. Because rows of the same school are **not independent**, the documentation requires group-aware (`school_id`) or temporal splitting ([ML_DATA_PREPARATION_PLAN.md](../../pre_development/07_data_science/ML_DATA_PREPARATION_PLAN.md)).

Panel structure: 80% of simulated schools exist from 2015. The remaining 20% open in a random year between 2016 and 2024 and start smaller (unbalanced panel). The output is trimmed to exactly the requested number of rows, so the last school can be partially observed. Average 9.0 years per school; median 10.

## 3. Generation methodology

### 3.1 Pipeline

```mermaid
flowchart LR
    A["Static school attributes<br/>+ latent quality q, hidden<br/>+ latent resource index r"] --> B["Annual panel simulation<br/>vectorised over schools"]
    B --> C[Derived indicators<br/>documented formulas]
    C --> D[Exam score =<br/>resources + hidden factors + noise]
    D --> E[Flatten active school-years,<br/>trim to N, define label]
    E --> F[(Reference CSV)]
    F --> G[Inject 32 issue types<br/>each cell ≤ 1 issue]
    G --> H[Insert duplicates<br/>at random positions]
    H --> I[(Raw CSV)]
    G --> J[(Injection log)]
```

*Figure 1. Dataset generation pipeline.*

### 3.2 Static school attributes
| Attribute | Generation |
|---|---|
| County | Categorical with seeded **random Dirichlet weights**; the number of schools per county is *not* based on real statistics (81–501 schools per county) |
| Region | Lookup: county → former province (8 groups) |
| Sub-county | Uniform among 3–8 synthetic labels per county (`<County> SC-NN`) |
| Urban/rural | Bernoulli with a county-level urbanisation probability (Beta(2,5) random draws, clipped 0.08–0.6; Nairobi 0.95 and Mombasa 0.75 set as plainly urban counties) → 28.9% urban |
| Geographical location | Urban → Urban centre (55%) / Peri-urban (45%); Rural → Rural (75%) / Remote rural (25%) |
| Education level | 35% Secondary, 65% Primary → 34,107 / 65,893 rows |
| Ownership | Private with probability 0.12 (rural) or 0.32 (urban) → 18.2% private |
| School type | Primary: 90% Day, 3% Boarding, 7% Day and Boarding; Secondary: 50/30/20 |
| Funding source | Public: Government 60%, Government and community 35%, Donor supported 5%; Private: Fees 80%, Fees and sponsorship 20% |
| Water access | Ordinal latent (r + 0.8·urban + noise) cut into Piped / Borehole / Rainwater / Water vendor / No source |
| **Latent quality q** | N(0, 1). **Not exported.** Represents leadership, intake and community factors. |
| **Latent resource index r** | 0.45·urban + 0.6·private + county effect + 0.3·q − 0.4·remote + N(0, 0.6). **Not exported.** |

County effects on resources (N(0, 0.35)) and scores (N(0, 2.5)) are **seeded random numbers**. They do not encode, and must not be read as, real regional conditions.

### 3.3 Annual panel (per school, per year)
A time-varying index is defined as `r_t = r + 0.025·t + N(0, 0.12)` (slow improvement).

| Variable group | Generation (summary) |
|---|---|
| Enrollment | Log-normal base (median 380–600 by level and location; ×0.55 for private), school growth rate N(2%, 3.5%) plus yearly noise; new schools start at 60% and ramp up. Female ~ Binomial(total, p≈0.5); male = total − female. Special needs ~ Binomial(total, Beta(2,80)). |
| Teachers | Target pupil–teacher ratio by level and ownership (42/32/24/20) × exp(−0.22·r_t + noise); teachers = round(enrollment/PTR). Trained ~ Binomial(teachers, logistic(2 + 0.6·r_t)). Degree holders ~ Binomial(trained, ·). Experience: school mean plus drift. Availability = 100·logistic(2.6 + 0.4·r_t + noise). |
| Classrooms | Target pupils per classroom (48/42/28) × exp(−0.18·r_t + noise); good-condition ~ Binomial(classrooms, logistic(0.6 + 0.9·r_t)); building condition from the good share plus assessment noise. |
| Facilities | Probabilities from r_t, urban and remoteness. A **static uniform threshold per school** makes facilities persist across years. Internet only with electricity; computers ~ Poisson((enrollment/80)·e^{0.7 r_t}) only with electricity; computer lab if ≥ 10 computers (85%). |
| Textbooks | Core ratio = clip(0.55 + 0.18·r_t + school and year noise, 0.05, 1.6); subject counts = enrollment × ratio × subject noise; "other subjects" scaled by the number of other subjects (2 primary, 5 secondary). |
| Finance (KES, synthetic, nominal) | Per-pupil base (public primary 4,500; public secondary 28,000; private primary 45,000; private secondary 110,000) × exp(0.25·r_t + noise) × 1.05^t; budget = enrollment × per-pupil (rounded to 100). Expenditure = budget × U(0.78, 0.99); infrastructure and materials budgets are shares of the budget. **These are not real Kenyan capitation or fee levels.** |

### 3.4 Derived indicators (exact formulas)
| Indicator | Formula |
|---|---|
| `pupil_teacher_ratio` | total_enrollment / total_teachers |
| `textbook_to_pupil_ratio` | (maths + English + science textbooks) / (3 × total_enrollment) |
| `pupils_per_classroom` | total_enrollment / total_classrooms |
| `funding_per_pupil` | annual_school_budget / total_enrollment |
| `trained_teacher_ratio` | trained_teachers / total_teachers |
| `infrastructure_score` | 25·good_share + 15·electricity + 15·water_weight + 15·min(1, 30·sanitation/enrollment) + 10·library + 10·laboratory + 5·internet + 5·computer_lab (water weights: Piped/Borehole 1, Rainwater 0.6, Vendor 0.3, No source 0) |
| `resource_availability_score` | 25·[min(1, 40/PTR) + min(1, TPR) + min(1, 45/PPC) + trained_ratio] |
| `resource_adequacy_indicator` | Adequate ≥ 85; Moderate 70–84.99; Inadequate < 70 (cut-offs chosen from the synthetic distribution: 52% / 37% / 10%) |
| `enrollment_growth_rate` | 100·(enr_t − enr_{t−1}) / enr_{t−1} |

The benchmarks 40 (PTR), 45 (pupils per classroom) and 30 (pupils per sanitation unit) are **synthetic analytical reference points**, not official norms.

### 3.5 Examination score (target)
```
score = 47 + 4.0·q + county_effect + year_effect
        − 7.0·(ln PTR − ln 35)          + 9.0·(min(TPR, 1.2) − 0.6)
        + 0.10·(infrastructure_score − 55) + 8.0·(trained_ratio − 0.85)
        − 0.06·(pupils_per_classroom − 45) + 0.25·(availability − 90)
        + 0.15·(experience − 10)        + 4.0·private + 1.5·urban
        + u_t  (school AR(1) shock: u_t = 0.6·u_{t−1} + N(0, 2.5))
        + ε    (N(0, 4.5))
clipped to [0, 100], rounded to 2 dp
```

Design intentions:
- **Imperfect predictability:** the hidden q, the AR(1) shocks and ε account for a large share of the variance. Measured: Linear Regression with resource features reaches R² ≈ 0.64 under GroupKFold, not ≈ 1. This level of predictability is a **consequence of the generator's parameters**: the noise terms were set during development so that the data is learnable but not trivially predictable. It is therefore not an empirical finding, and the preliminary model results must be reported as properties of the synthetic data.
- **Non-linearity:** the log PTR effect and the saturating textbook effect, which a linear model approximates only partially (useful for residual-analysis teaching).
- **Confounding:** q affects both resources (through r) and scores. Regression coefficients therefore do not equal the generating "effects". This illustrates why associations are not causal.
- **Persistence:** `previous_year_mean_score` correlates with the current score (r = 0.80).
- The scale is a synthetic standardised 0–100 measure, **not** equivalent to KCPE, KCSE, KPSEA or any official grading.

Clipping at 0 affects 3 rows, and 24 rows have scores of 10 or below. Mean 51.4, SD 11.7, skewness 0.02 (verified 2026-12-03).

### 3.6 Underperformance target
`underperformance_status = 1` if `mean_exam_score` < the 25th percentile of its **(academic_year × education_level) cohort**, else 0.

Justification:
1. No official pass mark exists for a synthetic scale, so a **relative** definition ("lowest quartile among comparable schools in the same year") is more defensible than an arbitrary absolute cut-off.
2. Cohorting by year neutralises year-to-year scale shifts. Cohorting by level avoids comparing primary with secondary results.
3. The quartile is fixed **before** any modelling and was **not tuned** for model performance. It yields a moderately imbalanced target (24.98% positive) that is realistic for a screening task.
4. It is a synthetic analytical definition, **not** an official Kenyan designation. An absolute-threshold alternative (e.g., score < 40) is recommended as a sensitivity analysis.
5. **The project supervisor has approved this definition** (recorded 2026-12-03). It is the default for all reported results.

`performance_category` (Excellent ≥ 70, Good 55–69.99, Average 40–54.99, Below average < 40) is a descriptive band and a direct function of the target (leakage: high).

## 4. Data-quality problem generation

An `Injector` copies the reference data and applies issues by randomly sampling rows (seeded). **Each (row, column) cell receives at most one injected issue**, so every change is recorded exactly in `reference/data_quality_injection_log.csv` (columns: `record_id, column, issue_type, original_value, injected_value`). Rates are fractions of the 100,000 reference rows.

| Issue type | Column(s) | Count | Mechanism |
|---|---|---|---|
| missing_mcar | 25 columns (e.g., special needs 5%, experience 4%, computers 3%, budgets 3%) | 44,900 | Completely random blanking |
| missing_mar | annual_school_budget | 2,000 | Private schools 3× more likely to be blank |
| missing_target | mean_exam_score + performance_category + underperformance_status | 1,500 rows (4,500 cells) | Score and its labels unavailable together |
| categorical_variant | 13 categorical columns | 25,500 | Case changes, padding, abbreviations, misspellings ("Pubic", "Govt", "Pvt", "Bore hole") |
| spelling_variant | county | 1,500 | Real-world alternative spellings (Muranga, Elgeyo Marakwet, Homabay, Nairobi City, …) |
| binary_variant | 5 Yes/No flags + underperformance_status | 21,000 | y/n, 1/0, True/false, YES, padded |
| thousands_separator | budget, enrollment | 3,000 | "1,234,500", "1,050" |
| currency_prefix | annual_school_budget | 1,000 | "KES 1234500" |
| percent_suffix | mean_exam_score, teacher_availability | 1,300 | "54.3%" |
| text_in_numeric | 6 numeric columns | 1,400 | "N/A", "unknown", "-", "?", "nil", "not reported" |
| sentinel_value | computer_count, sanitation, experience | 300 | −999, 9999 |
| negative_value | enrollment, experience | 100 | Sign flipped |
| impossible_zero | total_teachers | 80 | Set to 0 |
| division_by_zero | pupil_teacher_ratio | 80 | "inf" on the zero-teacher rows |
| out_of_range | mean_exam_score, teacher_availability, infrastructure_score | 300 | < 0 or > 100 |
| outlier_extra_zero | total_enrollment | 120 | ×10 entry error |
| outlier_unit_error | annual_school_budget | 160 | ×1000 or ÷1000 |
| outlier_spike | textbooks_mathematics | 50 | ×20 |
| sum_mismatch | male_enrollment, total_textbooks | 900 | Parts ≠ total |
| component_exceeds_total | trained teachers, good classrooms, expenditure | 900 | Part > whole |
| flag_count_conflict | laboratory flag, library access | 500 | "No" lab but count > 0; access without library |
| dependency_conflict | electricity, computer_count | 350 | Internet without electricity; computer lab with 0 computers |
| geo_conflict | urban_rural | 200 | Contradicts geographical_location |
| subcounty_county_mismatch | sub_county | 300 | Sub-county from another county |
| stale_derived_value | pupil_teacher_ratio, funding_per_pupil | 900 | Multiplied by U(0.5, 1.5) |
| invalid_ratio | textbook_to_pupil_ratio | 100 | Negative or > 10 |
| identifier_format | school_id | 500 | "sch-000123", "SCH000123", "SCH-123", "123", padded |
| missing_identifier | school_id | 200 | Blank |
| whitespace_case | school_name | 1,000 | UPPER or lower case, double spaces |
| year_format | academic_year | 600 | "2019/2020", "2019.0", "FY2019", "'2019", " 2019" |
| exact_duplicate | whole row | 800 | Copied rows at random positions |
| conflicting_duplicate | total_teachers | 200 | Same record, teacher count ±1–3 |

Design limits: about 0.9% of all cells are blank, and no column exceeds 5% missingness. **No rows were removed**: every reference `record_id` is present in the raw file (verified).

## 5. Limitations
1. **Relationships are assumed, not observed.** Any "finding" re-discovers the generator's equations. Results demonstrate methodology only.
2. Distributions (enrollment, budgets, ratios) are plausible by construction but **not calibrated** to official Kenyan statistics.
3. County differences are random. Do not interpret county rankings.
4. The examination scale and the underperformance definition are synthetic.
5. Real data contains problems not simulated here (for example, column-name drift, multi-file joins, free-text comments, encoding errors, MNAR missingness driven by performance).
6. School names are invented syllable combinations. Any resemblance to a real school is coincidental.
7. The CBC-era structure (junior, senior school) is simplified to Primary and Secondary.

## 6. Reproducibility instructions

```bash
# from the repository root, with Python ≥ 3.10, numpy and pandas installed
python dataset/scripts/generate_dataset.py                       # default 100,000 rows, seed 20251203
python dataset/scripts/generate_dataset.py --n-records 150000    # any size 50,000–150,000
python dataset/scripts/generate_dataset.py --seed 7 --output-dir ./alt_dataset
python dataset/scripts/validate_dataset.py --write-preview dataset/documentation/DATASET_PREVIEW.md
```

Outputs are deterministic for a given seed, size and library major versions. Different NumPy versions *may* change random streams. Record versions alongside results (`dataset/validation/generation_summary.json` does this automatically).

**Verified on 2026-12-03.** Regenerating with the default seed (NumPy 2.5.5, pandas 3.1.1, Python 3.15.2, Windows) reproduced the raw file, the reference file, the injection log, the schema and the data dictionary byte-for-byte. Only the run time recorded in `generation_summary.json` differed.

**Line endings.** pandas writes CSV files with the operating system's line separator. The committed CSVs were written on Windows, so they use CRLF line endings, and `.gitattributes` (`*.csv -text`) stores them byte-exact. On Linux or macOS the generator writes LF line endings: the content is identical but the byte hash differs. To compare files across platforms, use the **LF-normalised SHA-256** in [dataset_integrity_report.md](../validation/dataset_integrity_report.md).

**Independent integrity check.** `python dataset/scripts/verify_dataset_integrity.py` cross-checks the raw file, the reference file and the injection log without reusing the generator or the validator. See §7.

## 7. Independent integrity verification (2026-12-03)

`verify_dataset_integrity.py` passed 31 of 31 checks. Key results:

| Check | Result |
|---|---|
| Shapes | Reference 100,000 × 61; raw 101,000 × 61; column order identical to the schema |
| Coverage | 11,081 schools; 47 counties (identical to the schema list); 8 former provinces; academic years 2015–2024; 1–10 records per school (median 10) |
| Keys | `record_id` and (`school_id`, `academic_year`) unique in the reference |
| Linkage | Every raw row maps to a reference record through `record_id`, and every reference record is present in the raw file |
| Duplicates | 800 exact and 200 conflicting duplicates, matching the log. Conflicting copies differ from their original only in `total_teachers` |
| Log completeness | The 113,740 raw cells that differ from the reference are **exactly** the 113,740 cell-level log entries. No change is unlogged |
| Log accuracy | Every logged original value equals the reference value, and every logged injected value equals the raw value |
| Issue types | 32 distinct types in the log |
| Provenance | Every row in both files is labelled `SYNTHETIC` |
| Dictionary | All 61 columns are documented in `DATA_DICTIONARY.md` |

**Finding relevant to cleaning.** Duplicates were inserted at random positions, so the inserted conflicting copy comes *before* its original row in 102 of the 200 cases. A "keep first" rule therefore keeps the wrong `total_teachers` value for 102 records. The rule "keep the copy where `total_teachers = trained_teachers + untrained_teachers`" selects the original row in 194 of the 200 groups; in the other 6, another injected issue breaks the sum. The cleaning guidance in the [quality report](DATASET_QUALITY_REPORT.md) and the requirement FR-DC-02 were updated accordingly.

