"""
schema_definition.py
====================

Single source of truth for the synthetic school-year dataset:

* the Kenyan county -> region (former province) mapping and the SYNTHETIC
  sub-county labels used by the generator;
* the column specification (type, unit, range, allowed values, nullability,
  validation rules, modelling suitability, leakage risk, handling advice);
* helpers that render ``dataset_schema.json`` and ``DATA_DICTIONARY.md``.

Both ``generate_dataset.py`` and ``validate_dataset.py`` import this module so
that the generator, the validator and the documentation can never disagree.

SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE
EXPERIMENTATION AND SYSTEM DEVELOPMENT. Nothing in this module describes real
Kenyan schools, budgets, examination results or official standards.
"""

from __future__ import annotations

import json
from pathlib import Path

SYNTHETIC_DECLARATION = (
    "SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, "
    "DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT."
)

SCHEMA_VERSION = "1.0.0"

# ---------------------------------------------------------------------------
# Geography
# ---------------------------------------------------------------------------
# The 47 counties established under the Constitution of Kenya (2010), grouped
# by the eight former provinces. The former provinces are no longer
# administrative units; they are used here only as a convenient, widely
# recognised analytical grouping ("region").
COUNTY_REGION: dict[str, str] = {
    "Mombasa": "Coast", "Kwale": "Coast", "Kilifi": "Coast",
    "Tana River": "Coast", "Lamu": "Coast", "Taita-Taveta": "Coast",
    "Garissa": "North Eastern", "Wajir": "North Eastern", "Mandera": "North Eastern",
    "Marsabit": "Eastern", "Isiolo": "Eastern", "Meru": "Eastern",
    "Tharaka-Nithi": "Eastern", "Embu": "Eastern", "Kitui": "Eastern",
    "Machakos": "Eastern", "Makueni": "Eastern",
    "Nyandarua": "Central", "Nyeri": "Central", "Kirinyaga": "Central",
    "Murang'a": "Central", "Kiambu": "Central",
    "Turkana": "Rift Valley", "West Pokot": "Rift Valley", "Samburu": "Rift Valley",
    "Trans Nzoia": "Rift Valley", "Uasin Gishu": "Rift Valley",
    "Elgeyo-Marakwet": "Rift Valley", "Nandi": "Rift Valley", "Baringo": "Rift Valley",
    "Laikipia": "Rift Valley", "Nakuru": "Rift Valley", "Narok": "Rift Valley",
    "Kajiado": "Rift Valley", "Kericho": "Rift Valley", "Bomet": "Rift Valley",
    "Kakamega": "Western", "Vihiga": "Western", "Bungoma": "Western", "Busia": "Western",
    "Siaya": "Nyanza", "Kisumu": "Nyanza", "Homa Bay": "Nyanza",
    "Migori": "Nyanza", "Kisii": "Nyanza", "Nyamira": "Nyanza",
    "Nairobi": "Nairobi",
}
COUNTIES: list[str] = list(COUNTY_REGION)
REGIONS: list[str] = sorted(set(COUNTY_REGION.values()))
assert len(COUNTIES) == 47, "Kenya has 47 counties"


def n_sub_counties(county_index: int) -> int:
    """Deterministic number (3-8) of SYNTHETIC sub-county labels per county."""
    return 3 + (county_index * 7) % 6


# Sub-county labels are deliberately synthetic ("<County> SC-01") because the
# project does not need, and should not imply, real sub-county statistics.
SUB_COUNTIES: dict[str, list[str]] = {
    c: [f"{c} SC-{k + 1:02d}" for k in range(n_sub_counties(i))]
    for i, c in enumerate(COUNTIES)
}

GEO_LOCATIONS_URBAN = ["Urban centre", "Peri-urban"]
GEO_LOCATIONS_RURAL = ["Rural", "Remote rural"]

YES_NO = ["Yes", "No"]

# Synthetic analytical benchmarks used in composite indicators. They are NOT
# official Kenyan norms; they are fixed reference points chosen so that the
# composite scores are interpretable and reproducible.
BENCHMARKS = {
    "pupil_teacher_ratio": 40.0,
    "pupils_per_classroom": 45.0,
    "pupils_per_sanitation_unit": 30.0,
    "textbook_to_pupil_ratio": 1.0,
}

WATER_ACCESS_WEIGHTS = {
    "Piped": 1.0, "Borehole": 1.0, "Rainwater harvesting": 0.6,
    "Water vendor": 0.3, "No source": 0.0,
}

UNDERPERFORMANCE_QUANTILE = 0.25

# ---------------------------------------------------------------------------
# Column specification
# ---------------------------------------------------------------------------


def _c(name, dtype, category, definition, *, unit="—", allowed=None, vmin=None,
       vmax=None, nullable=False, null_note="", rules=(), origin="original",
       model_use="feature", leakage="none", handling="", generation="",
       relevance="", cleaning="", fe="", pattern=None):
    return {
        "name": name, "dtype": dtype, "category": category,
        "definition": definition, "unit": unit, "allowed_values": allowed,
        "valid_min": vmin, "valid_max": vmax, "nullable": nullable,
        "null_note": null_note, "validation_rules": list(rules),
        "origin": origin, "model_use": model_use, "leakage": leakage,
        "recommended_handling": handling, "generation_method": generation,
        "analytical_relevance": relevance, "cleaning_considerations": cleaning,
        "feature_engineering_notes": fe, "pattern": pattern,
    }


YN_CLEAN = ("Binary flags are stored canonically as 'Yes'/'No'. The raw file "
            "contains variants (Y/N, 1/0, True/False, mixed case, padding) that "
            "must be mapped back to Yes/No.")

COLUMNS: list[dict] = [
    # ---------------- A. Identification ----------------
    _c("record_id", "string", "Identification",
       "Unique identifier of one school-year record in the generated reference data.",
       pattern=r"^REC-\d{7}$", rules=["Unique in the reference dataset",
                                      "Exact-duplicate rows in the raw file repeat the record_id"],
       origin="identifier", model_use="exclude",
       handling="Use only for traceability (joining raw rows to the reference/injection log). Never a feature.",
       generation="Sequential counter after sorting by school_id and academic_year.",
       relevance="Audit trail and verification of cleaning results.",
       cleaning="Repeated record_id values identify duplicate rows.",
       fe="None."),
    _c("record_provenance", "category", "Identification",
       "Constant provenance marker declaring every row synthetic.",
       allowed=["SYNTHETIC"], rules=["Must equal 'SYNTHETIC'"], origin="identifier",
       model_use="exclude", handling="Keep in every derived file so synthetic data cannot be mistaken for real data.",
       generation="Constant.", relevance="Ethical labelling of synthetic data.",
       cleaning="None expected.", fe="None (zero variance)."),
    _c("school_id", "string", "Identification",
       "Stable synthetic school identifier, constant across academic years.",
       pattern=r"^SCH-\d{6}$", nullable=False,
       rules=["Format SCH-NNNNNN", "(school_id, academic_year) must be unique after de-duplication",
              "Static school attributes (education_level, county, ownership) should be constant per school_id"],
       origin="identifier", model_use="exclude",
       handling="Group key for GroupKFold / group-based train-test splitting. Do not use as a predictor.",
       generation="Sequential SCH-000001 ... assigned to each simulated school.",
       relevance="Links repeated school-year observations; prevents school-level leakage when splitting.",
       cleaning="Raw file contains missing IDs and format variants (lower case, missing hyphen, unpadded, padding spaces). "
                "Normalise with a regex; rows with an unrecoverable ID can be re-linked via school_name + county or quarantined.",
       fe="None. Using the ID as a feature would memorise schools."),
    _c("school_name", "string", "Identification",
       "Synthetic school name built from invented syllables; any resemblance to a real school is coincidental.",
       rules=["Non-empty", "Constant per school_id"], origin="identifier", model_use="exclude",
       handling="Display only.", generation="Random invented word + optional suffix + level + 'School'.",
       relevance="Human-readable labels in comparisons and reports.",
       cleaning="Raw file has case changes, trailing spaces and doubled spaces; trim and title-case.",
       fe="None."),
    _c("academic_year", "integer", "Identification",
       "Academic (calendar) year of the observation.", unit="year", vmin=2015, vmax=2024,
       rules=["Integer between 2015 and 2024"], origin="identifier", model_use="conditional",
       handling="Use for temporal splits and trend analysis. May be included as a numeric trend term; never one-hot encode for forecasting unseen years.",
       generation="Each school observed from its opening year (2015 for ~80% of schools) to 2024.",
       relevance="Time dimension of the school-year panel.",
       cleaning="Raw file contains '2019/2020', '2019.0', 'FY2019', quoted and padded years; extract the first 4-digit year.",
       fe="Can derive years_since_first_observation."),
    _c("education_level", "category", "Identification",
       "Level of education offered by the school.", allowed=["Primary", "Secondary"],
       rules=["One of allowed values", "Constant per school_id"],
       handling="One-hot encode; also used to define underperformance cohorts.",
       generation="35% Secondary, 65% Primary.",
       relevance="Resource norms and cohort definitions differ by level.",
       cleaning="Variants such as 'primary', 'Pri.', 'Sec', 'Secondary School'.",
       fe="Interaction terms with resource ratios may be justified."),
    _c("school_type", "category", "Identification",
       "Residential arrangement of the school.", allowed=["Day", "Boarding", "Day and Boarding"],
       nullable=True, null_note="~0.8% missing in raw file (MCAR).",
       rules=["One of allowed values"], handling="One-hot encode; impute 'Unknown' or mode within education_level.",
       generation="Primary: 90% Day; Secondary: 50% Day, 30% Boarding, 20% Day and Boarding.",
       relevance="Boarding schools differ in resource profile.",
       cleaning="Variants 'day', 'Day School', 'BOARDING', 'Day & Boarding', 'Day/Boarding'.",
       fe="None."),
    _c("school_ownership", "category", "Identification",
       "Ownership/management category.", allowed=["Public", "Private"],
       rules=["One of allowed values", "Constant per school_id"],
       handling="One-hot encode. Note strong association with funding_per_pupil.",
       generation="Private probability 12% rural / 32% urban.",
       relevance="Major source of funding disparity; key grouping for equity analysis.",
       cleaning="Variants 'public', ' Public', 'Pubic', 'Govt', 'Pvt', 'PRIVATE'.",
       fe="Consider analysing public schools separately for resource-allocation questions."),
    # ---------------- Geography ----------------
    _c("county", "category", "Geography", "Kenyan county in which the school is (synthetically) located.",
       allowed=COUNTIES, nullable=True, null_note="~0.4% missing in raw file.",
       rules=["One of the 47 county names", "Must match region via COUNTY_REGION",
              "sub_county must belong to county"],
       handling="Use for grouping/geographic comparison. As a model feature use target encoding inside CV folds or region instead (47 levels).",
       generation="Sampled with seeded random (Dirichlet) weights — NOT real school counts per county.",
       relevance="Geographic disparity analysis.",
       cleaning="Raw file contains case/padding variants and alternative spellings (Muranga, Elgeyo Marakwet, Taita Taveta, Homabay, Nairobi City, ...). "
                "Map with a canonical lookup; missing county can be recovered from sub_county prefix.",
       fe="County-level aggregates (computed on training data only)."),
    _c("sub_county", "category", "Geography",
       "SYNTHETIC sub-county label of the form '<County> SC-NN'. Not a real administrative name.",
       nullable=True, null_note="~1% missing in raw file.",
       rules=["Must start with the canonical county name", "Must be one of SUB_COUNTIES[county]"],
       handling="Use for drill-down. High cardinality: avoid one-hot in models.",
       generation="Uniform among 3-8 synthetic labels per county.",
       relevance="Finer-grained disparity analysis.",
       cleaning="~0.3% of raw rows carry a sub_county from a different county (logical inconsistency).",
       fe="None recommended."),
    _c("region", "category", "Geography",
       "Former-province grouping of the county (analytical grouping only; provinces were replaced by counties in 2013).",
       allowed=REGIONS, rules=["Must equal COUNTY_REGION[county]"],
       handling="Low-cardinality geographic feature (8 levels); one-hot encode.",
       generation="Deterministic lookup from county.", relevance="Regional comparisons.",
       cleaning="Case and padding variants in raw file.", fe="Preferred over county as a model feature."),
    _c("geographical_location", "category", "Geography", "Settlement type of the school's location.",
       allowed=GEO_LOCATIONS_URBAN + GEO_LOCATIONS_RURAL,
       rules=["Urban centre / Peri-urban imply urban_rural = Urban",
              "Rural / Remote rural imply urban_rural = Rural"],
       handling="One-hot encode (4 levels) or ordinal (Urban centre > Peri-urban > Rural > Remote rural).",
       generation="Urban: 55% Urban centre, 45% Peri-urban; Rural: 75% Rural, 25% Remote rural.",
       relevance="Remoteness is associated with resource access.", cleaning="No injected issues; use to repair urban_rural.",
       fe="Ordinal remoteness index."),
    _c("urban_rural", "category", "Geography", "Binary urban/rural classification.", allowed=["Urban", "Rural"],
       nullable=True, null_note="~0.6% missing in raw file.",
       rules=["Consistent with geographical_location"],
       handling="Redundant with geographical_location; keep only one in linear models to avoid collinearity.",
       generation="Bernoulli with county-specific (seeded random) urbanisation probability.",
       relevance="Urban/rural disparity analysis.",
       cleaning="Variants 'urban', 'URBAN', 'Urb', 'Rural '; ~0.2% contradict geographical_location; missing values recoverable from geographical_location.",
       fe="None."),
    # ---------------- B. Enrollment ----------------
    _c("total_enrollment", "integer", "Enrollment", "Total number of enrolled learners (school-level aggregate).",
       unit="learners", vmin=1, vmax=10000, nullable=True, null_note="~0.3% missing in raw file.",
       rules=["> 0", "= male_enrollment + female_enrollment"],
       handling="Core denominator for ratios. Investigate extreme values (10x data-entry errors).",
       generation="Log-normal base by level, location and ownership; school-specific growth rate plus yearly noise.",
       relevance="Scale of the school; denominator of all per-pupil indicators.",
       cleaning="Raw file: negative values, 10x 'extra zero' errors, thousands separators ('1,050'), missing.",
       fe="log(total_enrollment) reduces skew."),
    _c("male_enrollment", "integer", "Enrollment", "Number of male learners.", unit="learners", vmin=0, vmax=10000,
       rules=["male + female = total"], handling="Use via female_share if gender balance is analysed.",
       generation="total - female_enrollment.", relevance="Gender parity (SDG 4.5).",
       cleaning="~0.5% raw rows break the sum rule.", fe="female_share = female/total."),
    _c("female_enrollment", "integer", "Enrollment", "Number of female learners.", unit="learners", vmin=0, vmax=10000,
       rules=["male + female = total"], handling="As above.",
       generation="Binomial(total, p) with p ~ Beta around 0.5.", relevance="Gender parity.",
       cleaning="Check against total.", fe="female_share."),
    _c("enrollment_growth_rate", "float", "Enrollment",
       "Percentage change in total enrollment relative to the previous academic year.", unit="%",
       vmin=-90, vmax=500, nullable=True,
       null_note="Structurally missing in a school's opening year (no previous enrollment).",
       rules=["= 100*(enr_t - enr_{t-1})/enr_{t-1}"], origin="derived",
       handling="Feature with care; impute structural nulls with 0 plus an indicator 'is_new_school'.",
       generation="Computed from simulated enrollment path.", relevance="Demand pressure on resources.",
       cleaning="Recompute after enrollment cleaning.", fe="Uses only past and current enrollment, no leakage."),
    _c("students_with_special_needs", "integer", "Enrollment",
       "Aggregate count of learners with identified special needs (no individual data).", unit="learners",
       vmin=0, vmax=10000, nullable=True, null_note="~5% missing in raw file (MCAR).",
       rules=["<= total_enrollment"], handling="Feature as share of enrollment; impute median share.",
       generation="Binomial(total, p) with p ~ Beta(2, 80).", relevance="Inclusion (SDG 4.5).",
       cleaning="Missing values.", fe="special_needs_share = count/total."),
    # ---------------- C. Teaching resources ----------------
    _c("total_teachers", "integer", "Teaching resources", "Number of teachers in post.", unit="teachers",
       vmin=1, vmax=500, nullable=True, null_note="~0.5% missing in raw file.",
       rules=[">= 1", "= trained_teachers + untrained_teachers"],
       handling="Component of pupil_teacher_ratio.",
       generation="round(enrollment / school-year PTR), PTR depends on level, ownership and latent resource index.",
       relevance="Teacher supply is a central resource-allocation variable.",
       cleaning="Raw file: zero teachers (impossible), text tokens ('N/A', 'unknown'), missing.",
       fe="Feeds pupil_teacher_ratio."),
    _c("trained_teachers", "integer", "Teaching resources", "Teachers holding a recognised teaching qualification.",
       unit="teachers", vmin=0, vmax=500, nullable=True, null_note="~1% missing in raw file.",
       rules=["<= total_teachers"], handling="Use via trained_teacher_ratio.",
       generation="Binomial(total_teachers, logistic(latent resource index)).",
       relevance="Teacher quality proxy.", cleaning="~0.3% raw rows exceed total_teachers.",
       fe="trained_teacher_ratio."),
    _c("untrained_teachers", "integer", "Teaching resources", "Teachers without a recognised teaching qualification.",
       unit="teachers", vmin=0, vmax=500, rules=["= total_teachers - trained_teachers"], origin="derived",
       model_use="exclude", handling="Redundant (perfectly collinear with total and trained). Exclude from linear models.",
       generation="total - trained.", relevance="Descriptive.", cleaning="Recompute after cleaning.",
       fe="None."),
    _c("teachers_with_degree", "integer", "Teaching resources",
       "Aggregate count of teachers holding a bachelor's degree or higher (qualification distribution).",
       unit="teachers", vmin=0, vmax=500, nullable=True, null_note="~3% missing in raw file.",
       rules=["<= trained_teachers"], handling="Use as share of total teachers.",
       generation="Binomial(trained, p) with p higher for secondary schools.",
       relevance="Qualification profile.", cleaning="Missing values.", fe="degree_share."),
    _c("teacher_experience_average", "float", "Teaching resources", "Mean years of teaching experience of staff.",
       unit="years", vmin=0, vmax=40, nullable=True, null_note="~4% missing (MCAR) in raw file.",
       rules=["0 <= value <= 40"], handling="Feature; impute median by education_level.",
       generation="School-level normal draw + slow drift, clipped 1-30.", relevance="Teaching experience.",
       cleaning="Raw file: negative values, sentinel -999/9999, text tokens.", fe="None."),
    _c("teacher_availability", "float", "Teaching resources",
       "Average percentage of scheduled teaching days on which teachers were present.", unit="%",
       vmin=0, vmax=100, nullable=True, null_note="~2% missing in raw file.",
       rules=["0 <= value <= 100"], handling="Feature.",
       generation="100 * logistic(2.6 + 0.4*resource index + noise).",
       relevance="Effective teacher time, distinct from headcount.",
       cleaning="Raw file: values > 100, '%' suffix strings.", fe="None."),
    # ---------------- D. Infrastructure ----------------
    _c("total_classrooms", "integer", "Infrastructure", "Number of classrooms in use.", unit="classrooms",
       vmin=1, vmax=300, nullable=True, null_note="~0.8% missing in raw file.",
       rules=[">= 1", "= classrooms_in_good_condition + classrooms_needing_repair"],
       handling="Component of pupils_per_classroom.", generation="round(enrollment / pupils-per-classroom target).",
       relevance="Physical capacity.", cleaning="Missing values.", fe="pupils_per_classroom."),
    _c("classrooms_in_good_condition", "integer", "Infrastructure", "Classrooms assessed as in good condition.",
       unit="classrooms", vmin=0, vmax=300, rules=["<= total_classrooms"],
       handling="Use via good-classroom share (inside infrastructure_score).",
       generation="Binomial(total_classrooms, logistic(resource index)).", relevance="Infrastructure quality.",
       cleaning="~0.3% raw rows exceed total_classrooms.", fe="good_classroom_share."),
    _c("classrooms_needing_repair", "integer", "Infrastructure", "Classrooms needing repair.", unit="classrooms",
       vmin=0, vmax=300, rules=["= total_classrooms - classrooms_in_good_condition"], origin="derived",
       model_use="exclude", handling="Redundant with the two columns above.", generation="total - good.",
       relevance="Maintenance backlog.", cleaning="Recompute.", fe="None."),
    _c("school_building_condition", "category", "Infrastructure", "Overall building condition rating.",
       allowed=["Good", "Fair", "Poor"], nullable=True, null_note="~1.5% missing in raw file.",
       rules=["One of allowed values"], handling="Ordinal encode Poor=0, Fair=1, Good=2.",
       generation="Thresholds on good-classroom share plus assessment noise.", relevance="Infrastructure quality.",
       cleaning="Case/padding variants.", fe="Ordinal encoding."),
    _c("laboratory_available", "category", "Infrastructure", "Whether the school has at least one science laboratory.",
       allowed=YES_NO, rules=["'No' implies laboratory_count = 0", "'Yes' implies laboratory_count >= 1"],
       handling="Binary encode.", generation="Bernoulli; much more likely for secondary schools.",
       relevance="Practical science provision.", cleaning=YN_CLEAN + " ~0.3% rows say 'No' while count > 0.",
       fe="Part of infrastructure_score."),
    _c("laboratory_count", "integer", "Infrastructure", "Number of science laboratories.", unit="laboratories",
       vmin=0, vmax=20, rules=["Consistent with laboratory_available"], handling="Feature or use the flag only.",
       generation="0 if no lab, else 1 + Poisson.", relevance="Science capacity.", cleaning="See flag.", fe="None."),
    _c("library_available", "category", "Infrastructure", "Whether the school has a library.", allowed=YES_NO,
       rules=["'No' implies library_access = 'No library'"], handling="Binary encode.", generation="Bernoulli(logistic).",
       relevance="Learning resources.", cleaning=YN_CLEAN, fe="Part of infrastructure_score."),
    _c("library_access", "category", "Infrastructure", "Level of learner access to library resources.",
       allowed=["No library", "Limited", "Full"], nullable=True, null_note="~1% missing in raw file.",
       rules=["'No library' iff library_available = 'No'"], handling="Ordinal encode.",
       generation="No library without a library; Full/Limited by logistic draw.", relevance="Effective library use.",
       cleaning="~0.2% rows show access without a library; case variants.", fe="Ordinal encoding."),
    _c("electricity_available", "category", "Infrastructure", "Whether the school has electricity (grid or off-grid).",
       allowed=YES_NO, rules=["'No' implies internet_available = 'No'", "'No' implies computer_lab_available = 'No'"],
       handling="Binary encode.", generation="Bernoulli(logistic of resource index, urban, remoteness).",
       relevance="Enabler of ICT and extended study.", cleaning=YN_CLEAN + " ~0.2% rows have internet but no electricity.",
       fe="Part of infrastructure_score."),
    _c("internet_available", "category", "Infrastructure", "Whether the school has internet connectivity.",
       allowed=YES_NO, rules=["'Yes' requires electricity_available = 'Yes'"], handling="Binary encode.",
       generation="Bernoulli only where electricity exists.", relevance="Digital access.", cleaning=YN_CLEAN,
       fe="Part of infrastructure_score."),
    _c("computer_count", "integer", "Infrastructure", "Number of working computers for learners.", unit="computers",
       vmin=0, vmax=1000, nullable=True, null_note="~3% missing in raw file.",
       rules=[">= 0", ">= 1 when computer_lab_available = 'Yes'"], handling="Feature (log1p) or per-pupil ratio.",
       generation="Poisson(enrollment/80 * exp(0.7*resource index)) when electricity exists.",
       relevance="ICT provision.", cleaning="Sentinel -999/9999, text tokens, ~0.15% zero despite computer lab.",
       fe="pupils_per_computer (guard zero division)."),
    _c("computer_lab_available", "category", "Infrastructure", "Whether the school has a computer laboratory.",
       allowed=YES_NO, rules=["'Yes' requires computer_count >= 1 and electricity"], handling="Binary encode.",
       generation="Yes when >= 10 computers and electricity (85% probability).", relevance="ICT provision.",
       cleaning=YN_CLEAN, fe="Part of infrastructure_score."),
    _c("sanitation_facilities", "integer", "Infrastructure", "Number of usable toilet/latrine units.", unit="units",
       vmin=0, vmax=1000, nullable=True, null_note="~1.5% missing in raw file.",
       rules=[">= 0"], handling="Use via pupils-per-unit adequacy (inside infrastructure_score).",
       generation="round(enrollment / pupils-per-unit), pupils-per-unit depends on resource index.",
       relevance="WASH conditions.", cleaning="Sentinels, text tokens, missing.", fe="sanitation adequacy."),
    _c("water_access", "category", "Infrastructure", "Main source of water at the school.",
       allowed=list(WATER_ACCESS_WEIGHTS), nullable=True, null_note="~2% missing in raw file.",
       rules=["One of allowed values"], handling="One-hot or weighted (see infrastructure_score).",
       generation="Ordinal latent (resource index + urban + noise) cut into categories.", relevance="WASH.",
       cleaning="Variants 'piped', 'Piped water', 'Bore hole', 'Rain water', 'No access', 'none'. Note: the canonical label is 'No source' (not 'None', which pandas reads as missing).", fe="Weight in infrastructure_score."),
    # ---------------- E. Learning materials ----------------
    _c("total_textbooks", "integer", "Learning materials", "Total textbooks held (sum of the four subject columns).",
       unit="books", vmin=0, vmax=200000, rules=["= mathematics + english + science + other"],
       origin="derived", model_use="exclude", handling="Redundant; use textbook_to_pupil_ratio.",
       generation="Sum of subject counts.", relevance="Descriptive.",
       cleaning="~0.4% raw rows do not equal the sum; recompute.", fe="None."),
    _c("textbooks_mathematics", "integer", "Learning materials", "Mathematics textbooks.", unit="books",
       vmin=0, vmax=50000, rules=[">= 0"], handling="Component of textbook_to_pupil_ratio.",
       generation="enrollment * school-year core textbook ratio * subject noise.", relevance="Core materials.",
       cleaning="Rare 20x spikes (outliers).", fe="Per-pupil ratio."),
    _c("textbooks_english", "integer", "Learning materials", "English textbooks.", unit="books",
       vmin=0, vmax=50000, rules=[">= 0"], handling="As above.", generation="As above.",
       relevance="Core materials.", cleaning="Text tokens.", fe="Per-pupil ratio."),
    _c("textbooks_science", "integer", "Learning materials", "Science textbooks.", unit="books",
       vmin=0, vmax=50000, nullable=True, null_note="~2% missing in raw file.", rules=[">= 0"],
       handling="As above.", generation="As above.", relevance="Core materials.", cleaning="Missing values.",
       fe="Per-pupil ratio."),
    _c("textbooks_other_subjects", "integer", "Learning materials", "Textbooks for all other subjects combined.",
       unit="books", vmin=0, vmax=150000, nullable=True, null_note="~2.5% missing in raw file.",
       rules=[">= 0"], handling="Descriptive.", generation="enrollment * ratio * number of other subjects.",
       relevance="Breadth of materials.", cleaning="Missing values.", fe="None."),
    _c("learning_materials_availability", "category", "Learning materials",
       "Self-reported adequacy of learning materials.", allowed=["Adequate", "Partially adequate", "Inadequate"],
       rules=["One of allowed values"], handling="Ordinal encode.",
       generation="Thresholds on textbook_to_pupil_ratio plus reporting noise.", relevance="Perceived adequacy.",
       cleaning="Variants 'adequate', 'Partially Adequate', 'partial', 'INADEQUATE'.", fe="Ordinal."),
    # ---------------- F. Finance ----------------
    _c("funding_source_category", "category", "Finance", "Principal funding source.",
       allowed=["Government", "Government and community", "Donor supported", "Fees", "Fees and sponsorship"],
       rules=["Public schools are expected to have a Government/Donor category (warning-level rule)"],
       handling="One-hot encode; collinear with ownership.",
       generation="Public: Government 60%, Government and community 35%, Donor supported 5%; Private: Fees 80%, Fees and sponsorship 20%.",
       relevance="Funding structure.", cleaning="Variants 'government', 'Govt', 'FEES'.", fe="None."),
    _c("annual_school_budget", "float", "Finance", "Total annual school budget (SYNTHETIC values, nominal).",
       unit="KES", vmin=1, vmax=1e10, nullable=True,
       null_note="~2% missing; Missing At Random — 3x more likely for private schools.",
       rules=["> 0", ">= annual_resource_expenditure", ">= infrastructure_budget + learning_materials_budget"],
       handling="Use via funding_per_pupil; log-transform.",
       generation="enrollment * synthetic per-pupil amount (by level/ownership) * exp(resource index + noise) * 5% nominal annual growth.",
       relevance="Financial resources.",
       cleaning="Raw: '1,234,500', 'KES 1234500', 1000x unit errors (both directions), text tokens.",
       fe="funding_per_pupil; deflate by year if comparing across years."),
    _c("annual_resource_expenditure", "float", "Finance", "Annual expenditure on resources (SYNTHETIC).", unit="KES",
       vmin=0, vmax=1e10, nullable=True, null_note="~2.5% missing.", rules=["<= annual_school_budget"],
       model_use="conditional", leakage="low",
       handling="Recorded at year end; exclude when predicting the same year's results at the start of the year.",
       generation="budget * Uniform(0.78, 0.99).", relevance="Budget execution.",
       cleaning="~0.3% raw rows exceed the budget.", fe="execution_rate = expenditure / budget."),
    _c("infrastructure_budget", "float", "Finance", "Budget allocated to infrastructure (SYNTHETIC).", unit="KES",
       vmin=0, vmax=1e10, nullable=True, null_note="~3% missing.", rules=["<= annual_school_budget"],
       handling="Use as share of budget.", generation="budget * clip(N(0.12, 0.05), 0.02, 0.30).",
       relevance="Allocation priorities.", cleaning="Missing values.", fe="infrastructure_budget_share."),
    _c("learning_materials_budget", "float", "Finance", "Budget allocated to learning materials (SYNTHETIC).",
       unit="KES", vmin=0, vmax=1e10, nullable=True, null_note="~3% missing.", rules=["<= annual_school_budget"],
       handling="Use as share of budget.", generation="budget * clip(N(0.10, 0.04), 0.02, 0.25).",
       relevance="Allocation priorities.", cleaning="Missing values.", fe="learning_materials_budget_share."),
    # ---------------- H. Derived indicators ----------------
    _c("pupil_teacher_ratio", "float", "Derived indicators", "total_enrollment / total_teachers.",
       unit="learners per teacher", vmin=0.5, vmax=300, nullable=True, null_note="~1.5% missing in raw file.",
       rules=["= total_enrollment / total_teachers (tolerance 0.01)"], origin="derived",
       handling="Recompute from cleaned components rather than trusting the supplied value.",
       generation="Exact formula on the reference data.", relevance="Primary teacher-supply indicator.",
       cleaning="Raw: stale values (~0.5%), 'inf' where teachers = 0, missing.",
       fe="log transform; benchmark 40 used in resource_availability_score."),
    _c("textbook_to_pupil_ratio", "float", "Derived indicators",
       "(textbooks_mathematics + textbooks_english + textbooks_science) / (3 * total_enrollment): core-subject books per learner per subject.",
       unit="books per learner per subject", vmin=0, vmax=10, rules=["Recomputable from components"],
       origin="derived", handling="Recompute after cleaning.", generation="Exact formula.",
       relevance="Learning-material availability; 1.0 = one book per learner per core subject.",
       cleaning="~0.1% invalid (negative or > 10) values in raw file.", fe="Cap at 1.5 or use min(ratio, 1) for adequacy."),
    _c("pupils_per_classroom", "float", "Derived indicators", "total_enrollment / total_classrooms.",
       unit="learners per classroom", vmin=0.5, vmax=500, rules=["Recomputable from components"], origin="derived",
       handling="Recompute after cleaning.", generation="Exact formula.", relevance="Crowding.",
       cleaning="Recompute.", fe="Benchmark 45 used in resource_availability_score."),
    _c("funding_per_pupil", "float", "Derived indicators", "annual_school_budget / total_enrollment.",
       unit="KES per learner", vmin=0, vmax=1e7, nullable=True, null_note="Missing where the budget is missing.",
       rules=["= annual_school_budget / total_enrollment"], origin="derived",
       handling="Log-transform; dominated by ownership — consider within-ownership standardisation.",
       generation="Exact formula.", relevance="Financial equity indicator.",
       cleaning="~0.4% inconsistent values in raw file; recompute.", fe="log(funding_per_pupil)."),
    _c("trained_teacher_ratio", "float", "Derived indicators", "trained_teachers / total_teachers.",
       unit="proportion", vmin=0, vmax=1, rules=["0 <= value <= 1"], origin="derived",
       handling="Recompute after cleaning.", generation="Exact formula.", relevance="Teacher quality proxy.",
       cleaning="Recompute.", fe="Component of resource_availability_score."),
    _c("infrastructure_score", "float", "Derived indicators",
       "Composite 0-100: 25*good_classroom_share + 15*electricity + 15*water_weight + 15*min(1, 30*sanitation/enrollment) "
       "+ 10*library + 10*laboratory + 5*internet + 5*computer_lab.",
       unit="score (0-100)", vmin=0, vmax=100, nullable=True, null_note="~1% missing in raw file.",
       rules=["0 <= value <= 100", "Recomputable from components"], origin="derived",
       handling="Recompute from cleaned components. Avoid entering it together with all its components in one linear model.",
       generation="Exact formula.", relevance="Single interpretable infrastructure indicator.",
       cleaning="~0.1% values > 100 in raw file.", fe="Weights are analytical assumptions; test sensitivity."),
    _c("resource_availability_score", "float", "Derived indicators",
       "Composite 0-100: 25*min(1, 40/PTR) + 25*min(1, textbook_to_pupil_ratio) + 25*min(1, 45/pupils_per_classroom) + 25*trained_teacher_ratio.",
       unit="score (0-100)", vmin=0, vmax=100, rules=["0 <= value <= 100"], origin="derived",
       handling="Use either the composite or its components in a given model, not both.",
       generation="Exact formula.", relevance="Overall resource adequacy for disparity analysis.",
       cleaning="Recompute.", fe="Benchmarks are synthetic analytical assumptions."),
    _c("resource_adequacy_indicator", "category", "Derived indicators",
       "Band of resource_availability_score: Adequate (>= 85), Moderate (70-84.99), Inadequate (< 70). Bands are synthetic analytical cut-offs chosen from the score distribution, not official norms.",
       allowed=["Adequate", "Moderate", "Inadequate"], rules=["Consistent with resource_availability_score"],
       origin="derived", model_use="exclude",
       handling="Reporting/disparity label; redundant with the score in models.", generation="Fixed thresholds.",
       relevance="Communicates resource gaps to non-technical users.", cleaning="Case variants.", fe="None."),
    # ---------------- G. Performance ----------------
    _c("previous_year_mean_score", "float", "Academic performance",
       "mean_exam_score of the same school in the previous academic year.", unit="score (0-100)", vmin=0, vmax=100,
       nullable=True, null_note="Structurally missing in a school's opening year; ~1% additional MCAR missing in raw file.",
       rules=["Equals the previous year's mean_exam_score for the same school (reference data)"],
       model_use="conditional", leakage="low",
       handling="Legitimate for forecasting already-observed schools (temporal split). Exclude when the research question is generalisation to unseen schools or purely resource-based explanation.",
       generation="Lag of the simulated score (including an unobserved 2014 pre-period).",
       relevance="Performance persistence; strong predictor.",
       cleaning="Do not fill with the current score.", fe="Lag feature."),
    _c("mean_exam_score", "float", "Academic performance",
       "SYNTHETIC standardised mean examination score on a 0-100 scale. Not equivalent to any national examination grading system.",
       unit="score (0-100)", vmin=0, vmax=100, nullable=True, null_note="~1.5% missing in raw file (target missing).",
       rules=["0 <= value <= 100"], origin="target", model_use="target", leakage="high",
       handling="Linear Regression target. Rows with a missing target are excluded from supervised training (not imputed).",
       generation="Linear-plus-nonlinear function of resources, latent unobserved school quality, county effect, AR(1) school shocks and noise.",
       relevance="Outcome of interest.", cleaning="Raw: out-of-range values, '%' suffix strings, missing.",
       fe="Never derive predictors from it."),
    _c("performance_category", "category", "Academic performance",
       "Band of mean_exam_score: Excellent (>= 70), Good (55-69.99), Average (40-54.99), Below average (< 40).",
       allowed=["Excellent", "Good", "Average", "Below average"], nullable=True,
       null_note="Missing when mean_exam_score is missing.", rules=["Consistent with mean_exam_score"],
       origin="derived", model_use="exclude", leakage="high",
       handling="Descriptive only. NEVER a predictor (direct function of the target).",
       generation="Fixed bands on the score.", relevance="Reporting.", cleaning="Case variants.", fe="None."),
    # ---------------- I. Target ----------------
    _c("underperformance_status", "integer", "Classification target",
       "1 if mean_exam_score is below the 25th percentile of its (academic_year, education_level) cohort, else 0. "
       "A SYNTHETIC analytical definition, not an official designation.",
       allowed=[0, 1], nullable=True, null_note="Missing when mean_exam_score is missing.",
       rules=["Consistent with the cohort 25th percentile of mean_exam_score"], origin="target",
       model_use="target", leakage="high",
       handling="Logistic Regression target. Never use mean_exam_score, performance_category or this column as inputs when predicting it.",
       generation="Cohort percentile rule applied to reference scores before any modelling.",
       relevance="Identifies schools for further investigation.",
       cleaning="Raw: 'Yes'/'No', '1.0', 'TRUE' variants.", fe="None."),
]

COLUMN_NAMES = [c["name"] for c in COLUMNS]
COLUMN_BY_NAME = {c["name"]: c for c in COLUMNS}


def schema_document() -> dict:
    """Return the JSON-serialisable schema document."""
    return {
        "schema_version": SCHEMA_VERSION,
        "dataset": "school_performance_resource_allocation",
        "declaration": SYNTHETIC_DECLARATION,
        "record_granularity": "One row = one school in one academic year (school-year observation).",
        "primary_key": ["school_id", "academic_year"],
        "group_key_for_splitting": "school_id",
        "time_key": "academic_year",
        "targets": {
            "regression": "mean_exam_score",
            "classification": "underperformance_status",
        },
        "underperformance_definition": {
            "rule": "mean_exam_score < 25th percentile of the same academic_year x education_level cohort",
            "quantile": UNDERPERFORMANCE_QUANTILE,
            "official_standard": False,
        },
        "benchmarks_synthetic": BENCHMARKS,
        "water_access_weights": WATER_ACCESS_WEIGHTS,
        "geography": {
            "county_region": COUNTY_REGION,
            "sub_counties": SUB_COUNTIES,
            "note": "Counties and former-province regions are real names; sub-county labels are synthetic.",
        },
        "columns": [
            {
                "name": c["name"],
                "data_type": c["dtype"],
                "definition": c["definition"],
                "category": c["category"],
                "unit": c["unit"],
                "valid_range": {"min": c["valid_min"], "max": c["valid_max"]},
                "allowed_values": c["allowed_values"],
                "pattern": c["pattern"],
                "nullable": c["nullable"],
                "null_note": c["null_note"],
                "validation_rules": c["validation_rules"],
                "origin": c["origin"],
                "model_training_use": c["model_use"],
                "target_leakage_risk": c["leakage"],
                "recommended_handling": c["recommended_handling"],
            }
            for c in COLUMNS
        ],
    }


def write_schema_json(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(schema_document(), indent=2, ensure_ascii=False), encoding="utf-8")


def _fmt_allowed(c: dict) -> str:
    if c["allowed_values"] is None:
        return "—"
    vals = c["allowed_values"]
    if len(vals) > 10:
        return f"{len(vals)} values (see dataset_schema.json)"
    return ", ".join(str(v) for v in vals)


def _fmt_range(c: dict) -> str:
    if c["valid_min"] is None and c["valid_max"] is None:
        return "—"
    return f"{c['valid_min']} to {c['valid_max']}"


def write_data_dictionary(path: Path) -> None:
    """Render DATA_DICTIONARY.md from the column specification."""
    lines = [
        "# Data Dictionary — School-Level Performance and Resource Allocation Dataset",
        "",
        f"> **{SYNTHETIC_DECLARATION}**",
        "> It is not Kenyan government, ministry, county, school or examination data.",
        "",
        f"Schema version: `{SCHEMA_VERSION}` · Record granularity: **one school in one academic year** · "
        f"Primary key: `school_id` + `academic_year` · Columns: **{len(COLUMNS)}**",
        "",
        "This file is generated from `dataset/scripts/schema_definition.py` (the same specification used by the "
        "generator and validator). Edit the specification, not this file.",
        "",
        "## Legend",
        "",
        "| Term | Meaning |",
        "|---|---|",
        "| Origin | `original` = simulated directly; `derived` = computed from other columns; `identifier`; `target` |",
        "| Model use | `feature` = candidate predictor; `conditional` = only for some research questions; `exclude`; `target` |",
        "| Leakage risk | `high` = derived from / equal to a target; `low` = timing or design caveat; `none` |",
        "",
        "## Summary table",
        "",
        "| # | Variable | Category | Type | Unit | Origin | Model use | Leakage |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for i, c in enumerate(COLUMNS, 1):
        lines.append(f"| {i} | `{c['name']}` | {c['category']} | {c['dtype']} | {c['unit']} | "
                     f"{c['origin']} | {c['model_use']} | {c['leakage']} |")
    lines += ["", "## Variable details", ""]
    current = None
    for c in COLUMNS:
        if c["category"] != current:
            current = c["category"]
            lines += [f"### {current}", ""]
        rules = "; ".join(c["validation_rules"]) or "—"
        lines += [
            f"#### `{c['name']}`",
            "",
            "| Attribute | Value |",
            "|---|---|",
            f"| Description | {c['definition']} |",
            f"| Data type | {c['dtype']} |",
            f"| Unit | {c['unit']} |",
            f"| Possible values | {_fmt_allowed(c)} |",
            f"| Expected range | {_fmt_range(c)} |",
            f"| Nullable | {'Yes' if c['nullable'] else 'No'}{(' — ' + c['null_note']) if c['null_note'] else ''} |",
            f"| Validation rules | {rules} |",
            f"| Source / generation method | Synthetic. {c['generation_method']} |",
            f"| Analytical relevance | {c['analytical_relevance']} |",
            f"| Cleaning considerations | {c['cleaning_considerations']} |",
            f"| Feature engineering | {c['feature_engineering_notes']} |",
            f"| Model suitability | {c['model_use']} (leakage risk: {c['leakage']}). {c['recommended_handling']} |",
            "",
        ]
    lines += [
        "## Geography reference",
        "",
        "| Region (former province) | Counties |",
        "|---|---|",
    ]
    for reg in REGIONS:
        cs = [c for c, r in COUNTY_REGION.items() if r == reg]
        lines.append(f"| {reg} | {', '.join(cs)} |")
    lines += [
        "",
        "Sub-county labels follow the synthetic pattern `<County> SC-NN` (3–8 per county). They are not real "
        "sub-county names and must not be presented as such.",
        "",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":  # pragma: no cover
    root = Path(__file__).resolve().parents[1]
    write_schema_json(root / "schema" / "dataset_schema.json")
    write_data_dictionary(root / "documentation" / "DATA_DICTIONARY.md")
    print("Schema and data dictionary written.")
