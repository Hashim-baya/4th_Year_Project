#!/usr/bin/env python
"""
generate_dataset.py
===================

Reproducible generator for the SYNTHETIC school-year dataset used by the
"School-Level Performance and Resource Allocation Analytics System" project.

    SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE
    EXPERIMENTATION AND SYSTEM DEVELOPMENT.

The values do not describe real Kenyan schools, budgets or examination results.

Outputs (default locations relative to the ``dataset/`` folder)
---------------------------------------------------------------
reference/school_performance_resource_allocation_reference.csv
    Clean, internally consistent school-year records (ground truth).
raw/school_performance_resource_allocation_raw.csv
    The same records with controlled, documented data-quality problems plus
    inserted duplicate rows. This is the file users clean and analyse.
reference/data_quality_injection_log.csv
    One row per injected problem (record_id, column, issue type, original and
    injected value). For verifying cleaning results only.
schema/dataset_schema.json, documentation/DATA_DICTIONARY.md
    Rendered from schema_definition.py.
validation/generation_summary.json
    Parameters, counts and injected-issue totals.

Generation pipeline
-------------------
1. Simulate static school attributes (location, level, ownership, latent
   school quality ``q`` that is NOT exported, latent resource index ``r``).
2. Simulate an annual panel (2014 pre-period + output years) of enrollment,
   teachers, classrooms, facilities, textbooks and finance, all vectorised
   over schools with NumPy.
3. Compute derived indicators with documented formulas.
4. Simulate the examination score from resources + unobserved factors + noise
   (no indicator determines the score perfectly).
5. Flatten active school-years, trim to the requested size, define the
   underperformance label from cohort percentiles.
6. Copy to a raw frame and inject data-quality issues; each cell receives at
   most one injected issue so the injection log is exact.

Usage
-----
    python dataset/scripts/generate_dataset.py                    # 100,000 records, seed 20251203
    python dataset/scripts/generate_dataset.py --n-records 60000 --seed 7
    python dataset/scripts/generate_dataset.py --output-dir /tmp/out
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema_definition import (  # noqa: E402
    BENCHMARKS, COLUMN_NAMES, COUNTIES, COUNTY_REGION, SUB_COUNTIES,
    SYNTHETIC_DECLARATION, UNDERPERFORMANCE_QUANTILE, WATER_ACCESS_WEIGHTS,
    write_data_dictionary, write_schema_json,
)

DEFAULT_SEED = 20251203
DEFAULT_RECORDS = 100_000
MIN_RECORDS, MAX_RECORDS = 50_000, 150_000
FIRST_YEAR, LAST_YEAR = 2015, 2024

RAW_NAME = "school_performance_resource_allocation_raw.csv"
REF_NAME = "school_performance_resource_allocation_reference.csv"
LOG_NAME = "data_quality_injection_log.csv"


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-x))


# ---------------------------------------------------------------------------
# 1. Static school attributes
# ---------------------------------------------------------------------------
SYLLABLES = ["ka", "ri", "mo", "ta", "nu", "we", "li", "zi", "ba", "ko", "sa", "ndi",
             "mbe", "ga", "ru", "yo", "che", "pa", "lu", "ma", "ne", "to", "ki", "wa"]
NAME_SUFFIX = ["", "", "", " Hills", " Valley", " Springs", " Central", " Highway", " Junction", " View"]


def make_school_names(n, level, rng):
    k = rng.integers(2, 4, size=n)                       # 2-3 syllables
    s = rng.integers(0, len(SYLLABLES), size=(n, 3))
    syl = np.array(SYLLABLES)
    words = np.where(k == 3,
                     np.char.add(np.char.add(syl[s[:, 0]], syl[s[:, 1]]), syl[s[:, 2]]),
                     np.char.add(syl[s[:, 0]], syl[s[:, 1]]))
    words = np.char.capitalize(words)
    suffix = np.array(NAME_SUFFIX)[rng.integers(0, len(NAME_SUFFIX), size=n)]
    lvl = np.where(level == 1, " Secondary School", " Primary School")
    return np.char.add(np.char.add(words, suffix), lvl)


def generate_schools(n, rng, years):
    n_c = len(COUNTIES)
    county_w = rng.dirichlet(np.full(n_c, 8.0))           # synthetic, not real school counts
    county_idx = rng.choice(n_c, size=n, p=county_w)
    # Seeded random county effects. They are NOT derived from any real statistics.
    county_score_eff = rng.normal(0, 2.5, n_c)
    county_res_eff = rng.normal(0, 0.35, n_c)
    urban_p = np.clip(rng.beta(2, 5, n_c), 0.08, 0.6)
    urban_p[COUNTIES.index("Nairobi")] = 0.95
    urban_p[COUNTIES.index("Mombasa")] = 0.75

    urban = (rng.random(n) < urban_p[county_idx]).astype(int)
    geo = np.where(urban == 1,
                   np.where(rng.random(n) < 0.55, "Urban centre", "Peri-urban"),
                   np.where(rng.random(n) < 0.75, "Rural", "Remote rural"))
    remote = (geo == "Remote rural").astype(int)
    secondary = (rng.random(n) < 0.35).astype(int)
    private = (rng.random(n) < 0.12 + 0.20 * urban).astype(int)

    u = rng.random(n)
    school_type = np.where(
        secondary == 1,
        np.select([u < 0.50, u < 0.80], ["Day", "Boarding"], "Day and Boarding"),
        np.select([u < 0.90, u < 0.93], ["Day", "Boarding"], "Day and Boarding"))

    n_sc = np.array([len(SUB_COUNTIES[c]) for c in COUNTIES])
    sc_idx = (rng.random(n) * n_sc[county_idx]).astype(int)
    county = np.array(COUNTIES)[county_idx]
    sub_county = np.array([SUB_COUNTIES[c][i] for c, i in zip(county, sc_idx)])

    q = rng.normal(0, 1, n)                               # latent school quality (unobserved)
    r = (0.45 * urban + 0.6 * private + county_res_eff[county_idx] + 0.30 * q
         - 0.4 * remote + rng.normal(0, 0.6, n))         # latent resource index

    start_year = np.where(rng.random(n) < 0.80, years[0], rng.integers(years[0] + 1, years[-1] + 1, n))

    u2 = rng.random(n)
    funding = np.where(
        private == 1,
        np.where(u2 < 0.80, "Fees", "Fees and sponsorship"),
        np.select([u2 < 0.60, u2 < 0.95], ["Government", "Government and community"], "Donor supported"))

    w_lat = r + 0.8 * urban + rng.normal(0, 0.7, n)       # water-access ordinal latent
    water = np.select([w_lat > 1.0, w_lat > 0.1, w_lat > -0.7, w_lat > -1.2],
                      ["Piped", "Borehole", "Rainwater harvesting", "Water vendor"], "No source")

    return pd.DataFrame({
        "school_id": [f"SCH-{i + 1:06d}" for i in range(n)],
        "school_name": make_school_names(n, secondary, rng),
        "education_level": np.where(secondary == 1, "Secondary", "Primary"),
        "school_type": school_type,
        "school_ownership": np.where(private == 1, "Private", "Public"),
        "county": county, "sub_county": sub_county,
        "region": [COUNTY_REGION[c] for c in county],
        "geographical_location": geo,
        "urban_rural": np.where(urban == 1, "Urban", "Rural"),
        "funding_source_category": funding, "water_access": water,
        # hidden simulation state (never exported)
        "_urban": urban, "_remote": remote, "_secondary": secondary, "_private": private,
        "_q": q, "_r": r, "_start": start_year,
        "_county_score": county_score_eff[county_idx],
    })


# ---------------------------------------------------------------------------
# 2-4. Annual panel simulation
# ---------------------------------------------------------------------------
def simulate_panel(s: pd.DataFrame, rng, years):
    n = len(s)
    T = len(years) + 1                                    # period 0 = pre-period (year before first)
    yr = np.arange(T)
    urban, remote = s["_urban"].to_numpy(), s["_remote"].to_numpy()
    sec, priv = s["_secondary"].to_numpy(), s["_private"].to_numpy()
    q, r = s["_q"].to_numpy(), s["_r"].to_numpy()
    start = s["_start"].to_numpy()
    first_period = start - years[0] + 1                   # period index of the opening year
    first_period = np.where(start == years[0], 0, first_period)  # initial schools also exist in pre-period

    def col(x):
        return x[:, None]

    # time-varying resource index: slow improvement + yearly noise
    r_t = col(r) + 0.025 * yr[None, :] + rng.normal(0, 0.12, (n, T))

    # --- enrollment -------------------------------------------------------
    median = np.where(sec == 1, np.where(urban == 1, 520, 380), np.where(urban == 1, 600, 420))
    median = median * np.where(priv == 1, 0.55, 1.0)
    base = median * np.exp(rng.normal(0, 0.55, n))
    g = rng.normal(0.02, 0.035, n)
    enr = np.empty((n, T))
    enr[:, 0] = base
    for t in range(1, T):
        enr[:, t] = enr[:, t - 1] * np.exp(g + rng.normal(0, 0.04, n))
    # new schools open small and grow faster in early years
    for t in range(T):
        young = (t >= first_period) & (t - first_period < 3) & (start > years[0])
        enr[young, t] *= 0.6 + 0.13 * (t - first_period[young])
    enr = np.maximum(20, np.round(enr)).astype(np.int64)
    female_p = np.clip(rng.beta(60, 60, n) + np.where(sec == 1, rng.normal(0, 0.05, n), 0), 0.25, 0.75)
    female = rng.binomial(enr, col(female_p) * np.ones((1, T)))
    male = enr - female
    growth = np.full((n, T), np.nan)
    growth[:, 1:] = 100 * (enr[:, 1:] - enr[:, :-1]) / enr[:, :-1]
    sn_p = rng.beta(2, 80, n)
    special = rng.binomial(enr, col(sn_p) * np.ones((1, T)))

    # --- teachers ---------------------------------------------------------
    ptr_base = np.select([(priv == 0) & (sec == 0), (priv == 0) & (sec == 1), (priv == 1) & (sec == 0)],
                         [42.0, 32.0, 24.0], 20.0)
    ptr_target = col(ptr_base * np.exp(rng.normal(0, 0.18, n))) * np.exp(-0.22 * r_t + rng.normal(0, 0.08, (n, T)))
    teachers = np.maximum(1, np.round(enr / ptr_target)).astype(np.int64)
    tr_share = sigmoid(2.0 + 0.6 * r_t + col(rng.normal(0, 0.4, n)))
    trained = rng.binomial(teachers, tr_share)
    deg_p = sigmoid(np.where(sec == 1, 0.5, -0.8)[:, None] + 0.4 * r_t)
    degree = rng.binomial(trained, deg_p)
    exp_base = rng.normal(11 + 2 * (1 - priv) - urban, 3, n)
    experience = np.clip(col(exp_base) + 0.1 * yr[None, :] + rng.normal(0, 0.6, (n, T)), 1, 30).round(1)
    availability = (100 * sigmoid(2.6 + 0.4 * r_t + col(rng.normal(0, 0.35, n)) + rng.normal(0, 0.25, (n, T)))).round(1)

    # --- classrooms & facilities -----------------------------------------
    ppc_base = np.where(priv == 1, 28.0, np.where(sec == 1, 42.0, 48.0))
    ppc_target = col(ppc_base * np.exp(rng.normal(0, 0.15, n))) * np.exp(-0.18 * r_t + rng.normal(0, 0.06, (n, T)))
    classrooms = np.maximum(1, np.round(enr / ppc_target)).astype(np.int64)
    good = rng.binomial(classrooms, sigmoid(0.6 + 0.9 * r_t + col(rng.normal(0, 0.5, n))))
    repair = classrooms - good
    good_share = good / classrooms
    cond_obs = good_share + rng.normal(0, 0.10, (n, T))
    condition = np.select([cond_obs > 0.75, cond_obs > 0.45], ["Good", "Fair"], "Poor")

    # facilities: static uniform thresholds so facilities mostly persist across years
    def facility(p):
        return col(rng.random(n)) < p

    elec = facility(sigmoid(0.9 + 1.2 * r_t + 1.2 * col(urban) - 0.8 * col(remote)))
    internet = elec & facility(sigmoid(-1.2 + 1.3 * r_t + 0.9 * col(urban)))
    library = facility(sigmoid(-0.4 + 1.1 * r_t + 0.5 * col(sec)))
    lib_full = col(rng.random(n)) < sigmoid(0.2 + 0.8 * r_t)
    lib_access = np.where(library, np.where(lib_full, "Full", "Limited"), "No library")
    lab = facility(np.where(col(sec) == 1, sigmoid(1.0 + 1.2 * r_t), sigmoid(-2.5 + 0.8 * r_t)))
    lab_extra = col(rng.poisson(0.3 + 0.6 * sec * np.minimum(base / 600, 3)))
    lab_count = np.where(lab, 1 + np.minimum(lab_extra, 5), 0)
    comp_lambda = elec * (enr / 80.0) * np.exp(0.7 * r_t)
    computers = rng.poisson(comp_lambda)
    comp_lab = elec & (computers >= 10) & (col(rng.random(n)) < 0.85)
    ppu = 35 * np.exp(-0.25 * r_t + col(rng.normal(0, 0.3, n)))
    sanitation = np.maximum(1, np.round(enr / ppu)).astype(np.int64)
    water = s["water_access"].to_numpy()
    water_w = np.vectorize(WATER_ACCESS_WEIGHTS.get)(water)

    # --- learning materials ----------------------------------------------
    core_ratio = np.clip(0.55 + 0.18 * r_t + col(rng.normal(0, 0.15, n)) + rng.normal(0, 0.07, (n, T)), 0.05, 1.6)
    tb = {}
    for subj in ["mathematics", "english", "science"]:
        tb[subj] = np.round(enr * core_ratio * np.exp(rng.normal(0, 0.08, (n, T)))).astype(np.int64)
    n_other = np.where(sec == 1, 5, 2)
    tb["other"] = np.round(enr * core_ratio * 0.8 * col(n_other) * np.exp(rng.normal(0, 0.12, (n, T)))).astype(np.int64)
    total_tb = tb["mathematics"] + tb["english"] + tb["science"] + tb["other"]
    tpr = (tb["mathematics"] + tb["english"] + tb["science"]) / (3 * enr)
    lm_obs = tpr + rng.normal(0, 0.12, (n, T))
    lm_avail = np.select([lm_obs > 0.85, lm_obs > 0.5], ["Adequate", "Partially adequate"], "Inadequate")

    # --- finance (synthetic nominal KES) ---------------------------------
    pp_base = np.select([(priv == 0) & (sec == 0), (priv == 0) & (sec == 1), (priv == 1) & (sec == 0)],
                        [4_500.0, 28_000.0, 45_000.0], 110_000.0)
    per_pupil = (col(pp_base * np.exp(rng.normal(0, 0.25, n))) * np.exp(0.25 * r_t + rng.normal(0, 0.08, (n, T)))
                 * 1.05 ** yr[None, :])
    budget = np.round(enr * per_pupil, -2)
    expenditure = np.round(budget * rng.uniform(0.78, 0.99, (n, T)), -2)
    infra_b = np.round(budget * np.clip(rng.normal(0.12, 0.05, (n, T)), 0.02, 0.30), -2)
    lm_b = np.round(budget * np.clip(rng.normal(0.10, 0.04, (n, T)), 0.02, 0.25), -2)

    # --- derived indicators ----------------------------------------------
    ptr = enr / teachers
    ppc = enr / classrooms
    trained_ratio = trained / teachers
    fpp = budget / enr
    san_adequacy = np.minimum(1.0, sanitation * BENCHMARKS["pupils_per_sanitation_unit"] / enr)
    infra = (25 * good_share + 15 * elec + 15 * col(water_w) + 15 * san_adequacy + 10 * library
             + 10 * lab + 5 * internet + 5 * comp_lab)
    ras = 25 * (np.minimum(1, BENCHMARKS["pupil_teacher_ratio"] / ptr) + np.minimum(1, tpr)
                + np.minimum(1, BENCHMARKS["pupils_per_classroom"] / ppc) + trained_ratio)
    ras = np.round(ras, 2)                                # band on the published (rounded) value
    adequacy = np.select([ras >= 85, ras >= 70], ["Adequate", "Moderate"], "Inadequate")

    # --- examination score ------------------------------------------------
    year_eff = rng.normal(0, 0.8, T)
    u_ar = np.empty((n, T))
    u_ar[:, 0] = rng.normal(0, 2.5 / np.sqrt(1 - 0.6 ** 2), n)
    for t in range(1, T):
        u_ar[:, t] = 0.6 * u_ar[:, t - 1] + rng.normal(0, 2.5, n)
    score = (47.0
             + 4.0 * col(q) + col(s["_county_score"].to_numpy()) + year_eff[None, :]
             - 7.0 * (np.log(ptr) - np.log(35))
             + 9.0 * (np.minimum(tpr, 1.2) - 0.6)
             + 0.10 * (infra - 55)
             + 8.0 * (trained_ratio - 0.85)
             - 0.06 * (ppc - 45)
             + 0.25 * (availability - 90)
             + 0.15 * (experience - 10)
             + 4.0 * col(priv) + 1.5 * col(urban)
             + u_ar + rng.normal(0, 4.5, (n, T)))
    score = np.clip(score, 0, 100).round(2)
    prev = np.full((n, T), np.nan)
    prev[:, 1:] = score[:, :-1]
    perf_cat = np.select([score >= 70, score >= 55, score >= 40], ["Excellent", "Good", "Average"], "Below average")

    yn = lambda b: np.where(b, "Yes", "No")  # noqa: E731
    panel = {
        "total_enrollment": enr, "male_enrollment": male, "female_enrollment": female,
        "enrollment_growth_rate": np.round(growth, 2), "students_with_special_needs": special,
        "total_teachers": teachers, "trained_teachers": trained, "untrained_teachers": teachers - trained,
        "teachers_with_degree": degree, "teacher_experience_average": experience,
        "teacher_availability": availability,
        "total_classrooms": classrooms, "classrooms_in_good_condition": good, "classrooms_needing_repair": repair,
        "school_building_condition": condition, "laboratory_available": yn(lab), "laboratory_count": lab_count,
        "library_available": yn(library), "library_access": lib_access, "electricity_available": yn(elec),
        "internet_available": yn(internet), "computer_count": computers, "computer_lab_available": yn(comp_lab),
        "sanitation_facilities": sanitation,
        "total_textbooks": total_tb, "textbooks_mathematics": tb["mathematics"], "textbooks_english": tb["english"],
        "textbooks_science": tb["science"], "textbooks_other_subjects": tb["other"],
        "learning_materials_availability": lm_avail,
        "annual_school_budget": budget, "annual_resource_expenditure": expenditure,
        "infrastructure_budget": infra_b, "learning_materials_budget": lm_b,
        "pupil_teacher_ratio": np.round(ptr, 2), "textbook_to_pupil_ratio": np.round(tpr, 4),
        "pupils_per_classroom": np.round(ppc, 2), "funding_per_pupil": np.round(fpp, 2),
        "trained_teacher_ratio": np.round(trained_ratio, 4), "infrastructure_score": np.round(infra, 2),
        "resource_availability_score": np.round(ras, 2), "resource_adequacy_indicator": adequacy,
        "previous_year_mean_score": prev, "mean_exam_score": score, "performance_category": perf_cat,
    }
    return panel, first_period


def build_reference(n_records, seed, years):
    rng = np.random.default_rng(seed)
    avg_years = 0.8 * len(years) + 0.2 * (len(years) - 1) / 2
    n_schools = int(np.ceil(n_records / avg_years * 1.05)) + 50
    schools = generate_schools(n_schools, rng, years)
    panel, first_period = simulate_panel(schools, rng, years)

    T = len(years) + 1
    periods = np.arange(1, T)                             # output periods (exclude pre-period 0)
    active = periods[None, :] >= np.maximum(first_period, 1)[:, None]
    si, pi = np.nonzero(active)                           # row-major => sorted by school then year
    if len(si) < n_records:
        raise RuntimeError("Not enough simulated school-years; increase oversampling.")
    si, pi = si[:n_records], pi[:n_records]
    tp = pi + 1                                           # period index into panel arrays

    static_cols = ["school_id", "school_name", "education_level", "school_type", "school_ownership", "county",
                   "sub_county", "region", "geographical_location", "urban_rural",
                   "funding_source_category", "water_access"]
    df = schools.iloc[si][static_cols].reset_index(drop=True)
    df["academic_year"] = years[0] + pi
    for k, arr in panel.items():
        df[k] = arr[si, tp]
    # opening year of a new school: no previous enrollment / score
    opening = (tp == first_period[si]) & (schools["_start"].to_numpy()[si] > years[0])
    df.loc[opening, ["enrollment_growth_rate", "previous_year_mean_score"]] = np.nan

    df.insert(0, "record_id", [f"REC-{i + 1:07d}" for i in range(len(df))])
    df.insert(1, "record_provenance", "SYNTHETIC")

    # Underperformance label: bottom quartile of the year x level cohort (defined before any modelling)
    q25 = df.groupby(["academic_year", "education_level"])["mean_exam_score"].transform(
        lambda x: x.quantile(UNDERPERFORMANCE_QUANTILE))
    df["underperformance_status"] = (df["mean_exam_score"] < q25).astype(int)

    int_cols = ["academic_year", "total_enrollment", "male_enrollment", "female_enrollment",
                "students_with_special_needs", "total_teachers", "trained_teachers", "untrained_teachers",
                "teachers_with_degree", "total_classrooms", "classrooms_in_good_condition",
                "classrooms_needing_repair", "laboratory_count", "computer_count", "sanitation_facilities",
                "total_textbooks", "textbooks_mathematics", "textbooks_english", "textbooks_science",
                "textbooks_other_subjects", "underperformance_status"]
    for c in int_cols:
        df[c] = df[c].astype("Int64")
    df = df[COLUMN_NAMES]
    return df, rng, n_schools


# ---------------------------------------------------------------------------
# 6. Controlled data-quality injection
# ---------------------------------------------------------------------------
TEXT_TOKENS = ["N/A", "n/a", "unknown", "-", "?", "not reported", "nil"]
YES_VARIANTS = ["yes", "YES", "Y", "1", "True", "true", " Yes", "y"]
NO_VARIANTS = ["no", "NO", "N", "0", "False", "false", "No ", "n"]
COUNTY_ALT = {
    "Murang'a": ["Muranga", "Murang`a", "MURANG'A"], "Elgeyo-Marakwet": ["Elgeyo Marakwet", "Elgeyo/Marakwet"],
    "Taita-Taveta": ["Taita Taveta", "Taita/Taveta"], "Tharaka-Nithi": ["Tharaka Nithi", "Tharaka"],
    "Homa Bay": ["Homabay", "Homa-Bay"], "Nairobi": ["Nairobi City", "Nbi"], "Trans Nzoia": ["Trans-Nzoia", "Transnzoia"],
    "Uasin Gishu": ["Uasin-Gishu", "Uasingishu"], "West Pokot": ["W. Pokot", "Westpokot"],
    "Tana River": ["Tana-River", "Tanariver"], "Mombasa": ["Mombassa"], "Kakamega": ["Kakamenga"],
}
CAT_VARIANTS = {
    "school_ownership": {"Public": ["public", "PUBLIC", " Public", "Pubic", "Govt"],
                         "Private": ["private", "PRIVATE", "Private ", "Pvt"]},
    "urban_rural": {"Urban": ["urban", "URBAN", "Urb", " Urban"], "Rural": ["rural", "RURAL", "Rural ", "Rur."]},
    "education_level": {"Primary": ["primary", "PRIMARY", "Pri.", "Primary School"],
                        "Secondary": ["secondary", "Sec", "SECONDARY", "Secondary School"]},
    "school_type": {"Day": ["day", "Day School", "DAY"], "Boarding": ["boarding", "BOARDING", "Boarding "],
                    "Day and Boarding": ["Day & Boarding", "Day/Boarding", "day and boarding"]},
    "water_access": {"Piped": ["piped", "Piped water", "PIPED"], "Borehole": ["BOREHOLE", "Bore hole", "borehole"],
                     "Rainwater harvesting": ["Rain water", "rainwater harvesting", "Rainwater"],
                     "Water vendor": ["water vendor", "Vendor", "Water Vendor "], "No source": ["none", "No access", "no source"]},
    "learning_materials_availability": {"Adequate": ["adequate", "ADEQUATE"],
                                        "Partially adequate": ["Partially Adequate", "partial", "Partially"],
                                        "Inadequate": ["inadequate", "INADEQUATE", "In adequate"]},
    "school_building_condition": {"Good": ["good", "GOOD"], "Fair": ["fair", "FAIR", "Fair "],
                                  "Poor": ["poor", "Poor ", "POOR"]},
    "funding_source_category": {"Government": ["government", "Govt", "GOVERNMENT"],
                                "Government and community": ["Govt & community", "government and community"],
                                "Donor supported": ["donor supported", "Donor"],
                                "Fees": ["fees", "FEES", "Fees "], "Fees and sponsorship": ["fees and sponsorship", "Fees & sponsorship"]},
    "library_access": {"No library": ["none", "No Library", "no library"], "Limited": ["limited", "LIMITED"], "Full": ["full", "FULL"]},
    "resource_adequacy_indicator": {"Adequate": ["adequate"], "Moderate": ["moderate", "MODERATE"],
                                    "Inadequate": ["inadequate"]},
    "performance_category": {"Excellent": ["excellent"], "Good": ["good"], "Average": ["average", "AVERAGE"],
                             "Below average": ["Below Average", "below average"]},
}


class Injector:
    """Applies data-quality issues; each (row, column) cell is modified at most once."""

    def __init__(self, ref: pd.DataFrame, rng):
        self.ref = ref
        self.raw = ref.astype(object).where(ref.notna(), None)
        self.rng = rng
        self.n = len(ref)
        self.touched = {c: np.zeros(self.n, dtype=bool) for c in ref.columns}
        self.log_parts = []

    def pick(self, col, frac, mask=None, cols_also=()):
        eligible = ~self.touched[col] & self.ref[col].notna().to_numpy()
        for c in cols_also:
            eligible &= ~self.touched[c]
        if mask is not None:
            eligible &= np.asarray(mask, dtype=bool)
        idx = np.flatnonzero(eligible)
        k = min(int(round(frac * self.n)), len(idx))
        return np.sort(self.rng.choice(idx, size=k, replace=False)) if k else idx[:0]

    def set(self, idx, col, values, issue):
        if len(idx) == 0:
            return
        if values is None or np.isscalar(values):
            values = [values] * len(idx)
        else:
            values = list(values)
        original = self.raw[col].iloc[idx].tolist()
        cpos = self.raw.columns.get_loc(col)
        for i, v in zip(idx, values):
            self.raw.iat[i, cpos] = v
        self.touched[col][idx] = True
        self.log_parts.append(pd.DataFrame({
            "record_id": self.ref["record_id"].to_numpy()[idx], "column": col, "issue_type": issue,
            "original_value": [("" if o is None else str(o)) for o in original],
            "injected_value": [("" if v is None else str(v)) for v in values],
        }))

    def refv(self, col, idx):
        return self.ref[col].to_numpy()[idx]

    def choice(self, options, k):
        return [options[i] for i in self.rng.integers(0, len(options), k)]


def inject_issues(ref: pd.DataFrame, rng):
    inj = Injector(ref, rng)
    R = ref
    yes = lambda c: (R[c] == "Yes").to_numpy()  # noqa: E731

    # --- A. logical inconsistencies ------------------------------------------
    i = inj.pick("male_enrollment", 0.005)
    inj.set(i, "male_enrollment", inj.refv("male_enrollment", i) + rng.integers(5, 60, len(i)), "sum_mismatch")
    i = inj.pick("trained_teachers", 0.003)
    inj.set(i, "trained_teachers", inj.refv("total_teachers", i) + rng.integers(1, 6, len(i)), "component_exceeds_total")
    i = inj.pick("classrooms_in_good_condition", 0.003)
    inj.set(i, "classrooms_in_good_condition", inj.refv("total_classrooms", i) + rng.integers(1, 4, len(i)),
            "component_exceeds_total")
    i = inj.pick("laboratory_available", 0.003, mask=yes("laboratory_available"))
    inj.set(i, "laboratory_available", "No", "flag_count_conflict")
    i = inj.pick("electricity_available", 0.002, mask=yes("internet_available"))
    inj.set(i, "electricity_available", "No", "dependency_conflict")
    i = inj.pick("computer_count", 0.0015, mask=yes("computer_lab_available"))
    inj.set(i, "computer_count", 0, "dependency_conflict")
    i = inj.pick("urban_rural", 0.002)
    inj.set(i, "urban_rural", np.where(inj.refv("urban_rural", i) == "Urban", "Rural", "Urban"), "geo_conflict")
    i = inj.pick("sub_county", 0.003)
    wrong = []
    for c in inj.refv("county", i):
        other = COUNTIES[(COUNTIES.index(c) + int(rng.integers(1, 47))) % 47]
        wrong.append(SUB_COUNTIES[other][0])
    inj.set(i, "sub_county", wrong, "subcounty_county_mismatch")
    i = inj.pick("annual_resource_expenditure", 0.003, cols_also=("annual_school_budget",))
    inj.set(i, "annual_resource_expenditure",
            np.round(inj.refv("annual_school_budget", i).astype(float) * rng.uniform(1.2, 2.0, len(i)), -2),
            "component_exceeds_total")
    i = inj.pick("total_textbooks", 0.004)
    inj.set(i, "total_textbooks", inj.refv("total_textbooks", i) + rng.choice([-1, 1], len(i)) * rng.integers(50, 500, len(i)),
            "sum_mismatch")
    i = inj.pick("library_access", 0.002, mask=(R["library_available"] == "No").to_numpy())
    inj.set(i, "library_access", inj.choice(["Full", "Limited"], len(i)), "flag_count_conflict")

    # --- B. invalid / impossible values --------------------------------------
    i = inj.pick("total_enrollment", 0.0005)
    inj.set(i, "total_enrollment", -inj.refv("total_enrollment", i), "negative_value")
    i = inj.pick("teacher_experience_average", 0.0005)
    inj.set(i, "teacher_experience_average", -inj.refv("teacher_experience_average", i), "negative_value")
    i = inj.pick("total_teachers", 0.0008, cols_also=("pupil_teacher_ratio",))
    inj.set(i, "total_teachers", 0, "impossible_zero")
    inj.set(i, "pupil_teacher_ratio", "inf", "division_by_zero")
    i = inj.pick("mean_exam_score", 0.001)
    bad = np.where(rng.random(len(i)) < 0.5, -rng.uniform(1, 10, len(i)), rng.uniform(101, 135, len(i))).round(2)
    inj.set(i, "mean_exam_score", bad, "out_of_range")
    i = inj.pick("teacher_availability", 0.001)
    inj.set(i, "teacher_availability", rng.uniform(100.5, 150, len(i)).round(1), "out_of_range")
    for c in ["computer_count", "sanitation_facilities", "teacher_experience_average"]:
        i = inj.pick(c, 0.001)
        inj.set(i, c, inj.choice([-999, 9999], len(i)), "sentinel_value")

    # --- C. error outliers (data-entry mistakes) -----------------------------
    i = inj.pick("total_enrollment", 0.0012)
    inj.set(i, "total_enrollment", inj.refv("total_enrollment", i) * 10, "outlier_extra_zero")
    i = inj.pick("annual_school_budget", 0.0008)
    inj.set(i, "annual_school_budget", inj.refv("annual_school_budget", i) * 1000, "outlier_unit_error")
    i = inj.pick("annual_school_budget", 0.0008)
    inj.set(i, "annual_school_budget", np.round(inj.refv("annual_school_budget", i).astype(float) / 1000, 1),
            "outlier_unit_error")
    i = inj.pick("textbooks_mathematics", 0.0005)
    inj.set(i, "textbooks_mathematics", inj.refv("textbooks_mathematics", i) * 20, "outlier_spike")

    # --- D. missing values -----------------------------------------------------
    missing_rates = {
        "teacher_experience_average": 0.04, "students_with_special_needs": 0.05, "computer_count": 0.03,
        "annual_resource_expenditure": 0.025, "infrastructure_budget": 0.03, "learning_materials_budget": 0.03,
        "textbooks_science": 0.02, "textbooks_other_subjects": 0.025, "water_access": 0.02,
        "sanitation_facilities": 0.015, "teacher_availability": 0.02, "school_building_condition": 0.015,
        "library_access": 0.01, "trained_teachers": 0.01, "teachers_with_degree": 0.03, "total_classrooms": 0.008,
        "previous_year_mean_score": 0.01, "sub_county": 0.01, "county": 0.004, "school_type": 0.008,
        "urban_rural": 0.006, "total_teachers": 0.005, "total_enrollment": 0.003,
        "pupil_teacher_ratio": 0.015, "infrastructure_score": 0.01,
    }
    for c, rate in missing_rates.items():
        i = inj.pick(c, rate)
        inj.set(i, c, None, "missing_mcar")
    # Missing At Random: private schools 3x more likely to omit the budget (overall ~2%)
    priv = (R["school_ownership"] == "Private").to_numpy()
    w = np.where(priv, 3.0, 1.0) * ~inj.touched["annual_school_budget"]
    k = int(0.02 * inj.n)
    i = np.sort(rng.choice(inj.n, size=k, replace=False, p=w / w.sum()))
    inj.set(i, "annual_school_budget", None, "missing_mar")
    # Missing target: score, band and label all unavailable
    i = inj.pick("mean_exam_score", 0.015, cols_also=("performance_category", "underperformance_status"))
    for c in ["mean_exam_score", "performance_category", "underperformance_status"]:
        inj.set(i, c, None, "missing_target")

    # --- E. non-numeric tokens in numeric columns -----------------------------
    for c, rate in {"total_teachers": 0.002, "computer_count": 0.003, "sanitation_facilities": 0.003,
                    "textbooks_english": 0.002, "annual_school_budget": 0.002,
                    "teacher_experience_average": 0.002}.items():
        i = inj.pick(c, rate)
        inj.set(i, c, inj.choice(TEXT_TOKENS, len(i)), "text_in_numeric")

    # --- F. mixed numeric formats ---------------------------------------------
    i = inj.pick("annual_school_budget", 0.02)
    inj.set(i, "annual_school_budget", [f"{v:,.0f}" for v in inj.refv("annual_school_budget", i)], "thousands_separator")
    i = inj.pick("annual_school_budget", 0.01)
    inj.set(i, "annual_school_budget", [f"KES {v:.0f}" for v in inj.refv("annual_school_budget", i)], "currency_prefix")
    i = inj.pick("total_enrollment", 0.01, mask=(R["total_enrollment"] >= 1000).to_numpy())
    inj.set(i, "total_enrollment", [f"{v:,}" for v in inj.refv("total_enrollment", i)], "thousands_separator")
    i = inj.pick("mean_exam_score", 0.003)
    inj.set(i, "mean_exam_score", [f"{v}%" for v in inj.refv("mean_exam_score", i)], "percent_suffix")
    i = inj.pick("teacher_availability", 0.01)
    inj.set(i, "teacher_availability", [f"{v}%" for v in inj.refv("teacher_availability", i)], "percent_suffix")

    # --- G. categorical inconsistencies ---------------------------------------
    cat_rates = {"school_ownership": 0.03, "urban_rural": 0.03, "education_level": 0.02, "school_type": 0.025,
                 "water_access": 0.025, "learning_materials_availability": 0.02, "school_building_condition": 0.02,
                 "funding_source_category": 0.015, "library_access": 0.015, "resource_adequacy_indicator": 0.01,
                 "performance_category": 0.01}
    for c, rate in cat_rates.items():
        i = inj.pick(c, rate)
        vals = [inj.choice(CAT_VARIANTS[c][v], 1)[0] for v in inj.refv(c, i)]
        inj.set(i, c, vals, "categorical_variant")
    i = inj.pick("region", 0.015)
    inj.set(i, "region", [inj.choice([v.lower(), v.upper(), f" {v}", f"{v} "], 1)[0] for v in inj.refv("region", i)],
            "categorical_variant")
    i = inj.pick("county", 0.02)
    inj.set(i, "county", [inj.choice([v.lower(), v.upper(), f" {v}", f"{v}  "], 1)[0] for v in inj.refv("county", i)],
            "categorical_variant")
    i = inj.pick("county", 0.015, mask=R["county"].isin(list(COUNTY_ALT)).to_numpy())
    inj.set(i, "county", [inj.choice(COUNTY_ALT[v], 1)[0] for v in inj.refv("county", i)], "spelling_variant")

    # --- H. binary representations ---------------------------------------------
    for c in ["laboratory_available", "library_available", "electricity_available", "internet_available",
              "computer_lab_available"]:
        i = inj.pick(c, 0.04)
        inj.set(i, c, [inj.choice(YES_VARIANTS if v == "Yes" else NO_VARIANTS, 1)[0] for v in inj.refv(c, i)],
                "binary_variant")
    i = inj.pick("underperformance_status", 0.01)
    inj.set(i, "underperformance_status",
            [inj.choice(["Yes", "1.0", "TRUE"] if v == 1 else ["No", "0.0", "FALSE"], 1)[0]
             for v in inj.refv("underperformance_status", i)], "binary_variant")

    # --- I. identifiers and year format ----------------------------------------
    i = inj.pick("school_id", 0.002)
    inj.set(i, "school_id", None, "missing_identifier")
    i = inj.pick("school_id", 0.005)
    fmt = []
    for v in inj.refv("school_id", i):
        num = v[4:]
        fmt.append(inj.choice([v.lower(), f"SCH{num}", f"SCH-{int(num)}", str(int(num)), f" {v} "], 1)[0])
    inj.set(i, "school_id", fmt, "identifier_format")
    i = inj.pick("school_name", 0.01)
    inj.set(i, "school_name", [inj.choice([v.upper(), v.lower(), f"{v}  ", v.replace(" ", "  ", 1)], 1)[0]
                               for v in inj.refv("school_name", i)], "whitespace_case")
    i = inj.pick("academic_year", 0.006)
    inj.set(i, "academic_year", [inj.choice([f"{y}/{y + 1}", f"{y}.0", f"FY{y}", f"'{y}", f" {y}"], 1)[0]
                                 for y in inj.refv("academic_year", i)], "year_format")

    # --- J. derived-value inconsistencies ---------------------------------------
    i = inj.pick("pupil_teacher_ratio", 0.005)
    inj.set(i, "pupil_teacher_ratio", np.round(inj.refv("pupil_teacher_ratio", i) * rng.uniform(0.6, 1.4, len(i)), 2),
            "stale_derived_value")
    i = inj.pick("funding_per_pupil", 0.004)
    inj.set(i, "funding_per_pupil", np.round(inj.refv("funding_per_pupil", i) * rng.uniform(0.5, 1.5, len(i)), 2),
            "stale_derived_value")
    i = inj.pick("textbook_to_pupil_ratio", 0.001)
    inj.set(i, "textbook_to_pupil_ratio", np.where(rng.random(len(i)) < 0.5, -inj.refv("textbook_to_pupil_ratio", i),
                                                   rng.uniform(12, 40, len(i)).round(2)), "invalid_ratio")
    i = inj.pick("infrastructure_score", 0.001)
    inj.set(i, "infrastructure_score", rng.uniform(100.5, 140, len(i)).round(2), "out_of_range")

    raw = inj.raw
    log = pd.concat(inj.log_parts, ignore_index=True)

    # --- K. duplicates (inserted at random positions) ---------------------------
    n_exact, n_conf = int(0.008 * inj.n), int(0.002 * inj.n)
    src = rng.choice(inj.n, size=n_exact + n_conf, replace=False)
    dups = raw.iloc[src].copy()
    conf_rows = dups.index[n_exact:]
    dup_log = [pd.DataFrame({"record_id": raw.loc[dups.index[:n_exact], "record_id"].to_numpy(), "column": "*",
                             "issue_type": "exact_duplicate", "original_value": "", "injected_value": "row repeated"})]
    tpos = raw.columns.get_loc("total_teachers")
    new_vals = []
    for j, ridx in enumerate(conf_rows):
        try:
            v = int(dups.iat[n_exact + j, tpos])
            nv = max(1, v + int(rng.choice([-3, -2, -1, 1, 2, 3])))
        except (TypeError, ValueError):
            nv = int(rng.integers(5, 40))
        new_vals.append(nv)
    dups.iloc[n_exact:, tpos] = new_vals
    dup_log.append(pd.DataFrame({"record_id": dups["record_id"].iloc[n_exact:].to_numpy(), "column": "total_teachers",
                                 "issue_type": "conflicting_duplicate", "original_value": "",
                                 "injected_value": [str(v) for v in new_vals]}))
    combined = pd.concat([raw, dups], ignore_index=True)
    # duplicates are placed at uniformly random positions in the file
    order = np.argsort(np.concatenate([np.arange(inj.n), rng.uniform(0, inj.n, len(src))]), kind="stable")
    raw = combined.iloc[order].reset_index(drop=True)
    log = pd.concat([log] + dup_log, ignore_index=True)
    return raw, log


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--n-records", type=int, default=DEFAULT_RECORDS,
                   help=f"Number of clean school-year records ({MIN_RECORDS:,}-{MAX_RECORDS:,}; default {DEFAULT_RECORDS:,}).")
    p.add_argument("--seed", type=int, default=DEFAULT_SEED, help=f"Random seed (default {DEFAULT_SEED}).")
    p.add_argument("--output-dir", type=Path, default=Path(__file__).resolve().parents[1],
                   help="Dataset root folder containing raw/, reference/, schema/ ... (default: dataset/).")
    p.add_argument("--raw-name", default=RAW_NAME)
    p.add_argument("--reference-name", default=REF_NAME)
    p.add_argument("--allow-any-size", action="store_true", help="Permit sizes outside 50k-150k (e.g. quick tests).")
    p.add_argument("--skip-docs", action="store_true", help="Do not rewrite dataset_schema.json / DATA_DICTIONARY.md.")
    return p.parse_args(argv)


def main(argv=None):
    a = parse_args(argv)
    if not a.allow_any_size and not (MIN_RECORDS <= a.n_records <= MAX_RECORDS):
        sys.exit(f"--n-records must be between {MIN_RECORDS:,} and {MAX_RECORDS:,} (or pass --allow-any-size).")
    t0 = time.time()
    years = list(range(FIRST_YEAR, LAST_YEAR + 1))
    print(f"{SYNTHETIC_DECLARATION}\nGenerating {a.n_records:,} school-year records (seed={a.seed}) ...")
    ref, rng, n_sim = build_reference(a.n_records, a.seed, years)
    print(f"  reference built: {ref.shape} from {ref['school_id'].nunique():,} schools ({time.time() - t0:.1f}s)")
    raw, log = inject_issues(ref, rng)
    print(f"  raw built: {raw.shape}; {len(log):,} injected issues ({time.time() - t0:.1f}s)")

    out = a.output_dir
    for sub in ["raw", "reference", "schema", "documentation", "validation"]:
        (out / sub).mkdir(parents=True, exist_ok=True)
    ref.to_csv(out / "reference" / a.reference_name, index=False)
    raw.to_csv(out / "raw" / a.raw_name, index=False)
    log.to_csv(out / "reference" / LOG_NAME, index=False)
    if not a.skip_docs:
        write_schema_json(out / "schema" / "dataset_schema.json")
        write_data_dictionary(out / "documentation" / "DATA_DICTIONARY.md")

    summary = {
        "declaration": SYNTHETIC_DECLARATION,
        "seed": a.seed, "requested_records": a.n_records, "years": [years[0], years[-1]],
        "simulated_schools": n_sim, "schools_in_output": int(ref["school_id"].nunique()),
        "reference_shape": list(ref.shape), "raw_shape": list(raw.shape),
        "injected_issues_total": int(len(log)),
        "injected_issues_by_type": log["issue_type"].value_counts().to_dict(),
        "injected_issues_by_column": log["column"].value_counts().to_dict(),
        "underperformance_rate_reference": round(float(ref["underperformance_status"].mean()), 4),
        "python": sys.version.split()[0], "numpy": np.__version__, "pandas": pd.__version__,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    (out / "validation" / "generation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(f"Done in {time.time() - t0:.1f}s -> {out}")


if __name__ == "__main__":
    main()
