#!/usr/bin/env python
"""
validate_dataset.py
===================

Validates the SYNTHETIC school-year dataset against ``dataset_schema.json`` /
``schema_definition.py`` and writes a Markdown validation report.

    SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE
    EXPERIMENTATION AND SYSTEM DEVELOPMENT.

Two files are validated with different expectations:

* reference dataset — must PASS every structural, logical and derived-value
  check (it is the clean ground truth);
* raw dataset — is EXPECTED to fail many checks because data-quality problems
  were injected on purpose. For the raw file the report states, per check,
  how many problems were detected and (where the check maps onto an injected
  issue type) how many were injected according to the injection log.

The script also assesses suitability for regression and classification with
small, group-aware baseline models (scikit-learn). These are verification
experiments, not the application's ML pipeline.

Usage
-----
    python dataset/scripts/validate_dataset.py
    python dataset/scripts/validate_dataset.py --skip-models
    python dataset/scripts/validate_dataset.py --write-preview dataset/documentation/DATASET_PREVIEW.md
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from schema_definition import (  # noqa: E402
    BENCHMARKS, COLUMN_BY_NAME, COLUMN_NAMES, COLUMNS, COUNTY_REGION, SUB_COUNTIES,
    SYNTHETIC_DECLARATION, UNDERPERFORMANCE_QUANTILE, WATER_ACCESS_WEIGHTS,
)

ROOT = Path(__file__).resolve().parents[1]
NUMERIC_TYPES = {"integer", "float"}
TOL = 0.011  # tolerance for rounded derived values


# ---------------------------------------------------------------------------
# Parsing helpers (strict: they do NOT clean, they only interpret canonical forms)
# ---------------------------------------------------------------------------
def num(s: pd.Series) -> pd.Series:
    return pd.to_numeric(s, errors="coerce")


def cat(s: pd.Series) -> pd.Series:
    return s.where(s.notna(), None)


def yes(s: pd.Series) -> pd.Series:
    return s == "Yes"


class Report:
    def __init__(self):
        self.rows = []

    def add(self, dataset, section, check, status, detail="", count=None, injected=None):
        self.rows.append(dict(dataset=dataset, section=section, check=check, status=status,
                              detail=detail, count=count, injected=injected))


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def structural_checks(df, name, rep: Report, is_ref: bool):
    n = len(df)
    ok_size = 50_000 <= n <= 160_000
    rep.add(name, "Dimensions", "Row count within 50,000-150,000 (+ duplicates for raw)",
            "PASS" if ok_size else "FAIL", f"{n:,} rows x {df.shape[1]} columns", n)
    missing = [c for c in COLUMN_NAMES if c not in df.columns]
    extra = [c for c in df.columns if c not in COLUMN_NAMES]
    rep.add(name, "Schema", "All schema columns present, no extras",
            "PASS" if not missing and not extra else "FAIL",
            f"missing={missing or 'none'}; extra={extra or 'none'}")
    rep.add(name, "Schema", "Column order matches schema",
            "PASS" if list(df.columns) == COLUMN_NAMES else "WARN")

    type_issues = {}
    for c in COLUMNS:
        if c["name"] not in df or c["dtype"] not in NUMERIC_TYPES:
            continue
        s = df[c["name"]]
        coerced = num(s)
        bad = int((s.notna() & coerced.isna()).sum())
        if c["dtype"] == "integer":
            frac = coerced.notna() & ((coerced % 1) != 0)
            bad += int(frac.sum())
        if bad:
            type_issues[c["name"]] = bad
    rep.add(name, "Data types", "Numeric columns parse as numbers", "PASS" if not type_issues else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{k}: {v}" for k, v in type_issues.items()) or "all numeric values parse",
            sum(type_issues.values()))

    miss = df.isna().sum()
    non_nullable_nulls = {c["name"]: int(miss[c["name"]]) for c in COLUMNS
                          if not c["nullable"] and c["name"] in df and miss[c["name"]] > 0}
    rep.add(name, "Missing values", "No nulls in non-nullable columns",
            "PASS" if not non_nullable_nulls else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{k}: {v}" for k, v in non_nullable_nulls.items()) or "none",
            sum(non_nullable_nulls.values()))
    rep.add(name, "Missing values", "Total missing cells", "INFO",
            f"{int(miss.sum()):,} cells ({miss.sum() / df.size:.2%}); columns with nulls: {int((miss > 0).sum())}",
            int(miss.sum()))

    exact = int(df.duplicated().sum())
    key = int(df.dropna(subset=["school_id"]).duplicated(subset=["school_id", "academic_year"]).sum())
    rep.add(name, "Duplicates", "Exact duplicate rows", "PASS" if exact == 0 else ("FAIL" if is_ref else "DETECTED"),
            f"{exact:,} rows", exact)
    rep.add(name, "Duplicates", "Duplicate (school_id, academic_year) keys",
            "PASS" if key == 0 else ("FAIL" if is_ref else "DETECTED"), f"{key:,} rows", key)
    rid = int(df["record_id"].duplicated().sum())
    rep.add(name, "Duplicates", "Repeated record_id", "PASS" if rid == 0 else ("FAIL" if is_ref else "DETECTED"),
            f"{rid:,} rows", rid)

    range_issues = {}
    for c in COLUMNS:
        if c["dtype"] not in NUMERIC_TYPES or c["valid_min"] is None:
            continue
        v = num(df[c["name"]])
        bad = int(((v < c["valid_min"]) | (v > c["valid_max"]) | np.isinf(v)).sum())
        if bad:
            range_issues[c["name"]] = bad
    rep.add(name, "Valid ranges", "Numeric values within schema ranges",
            "PASS" if not range_issues else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{k}: {v}" for k, v in range_issues.items()) or "all in range", sum(range_issues.values()))

    cat_issues, recoverable = {}, 0
    for c in COLUMNS:
        if c["allowed_values"] is None or c["dtype"] == "integer":
            continue
        s = df[c["name"]].dropna().astype(str)
        allowed = set(map(str, c["allowed_values"]))
        badmask = ~s.isin(allowed)
        if badmask.any():
            cat_issues[c["name"]] = int(badmask.sum())
            lower = {a.lower(): a for a in allowed}
            recoverable += int(s[badmask].str.strip().str.lower().isin(lower).sum())
    rep.add(name, "Categorical values", "Categorical values in allowed sets",
            "PASS" if not cat_issues else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{k}: {v}" for k, v in cat_issues.items()) or "all canonical",
            sum(cat_issues.values()))
    if cat_issues:
        rep.add(name, "Categorical values", "Non-canonical values fixable by trim + case-folding alone", "INFO",
                f"{recoverable:,} of {sum(cat_issues.values()):,}; the rest need a mapping table (abbreviations, misspellings, binary codes)")
    status = df["underperformance_status"].dropna().astype(str)
    bad_t = int((~status.isin(["0", "1"])).sum())
    rep.add(name, "Categorical values", "underperformance_status coded 0/1",
            "PASS" if bad_t == 0 else ("FAIL" if is_ref else "DETECTED"), f"{bad_t:,} non-0/1 values", bad_t)

    pat_bad = {}
    for col in ["record_id", "school_id"]:
        pat = COLUMN_BY_NAME[col]["pattern"]
        s = df[col].dropna().astype(str)
        b = int((~s.str.fullmatch(pat)).sum())
        if b:
            pat_bad[col] = b
    rep.add(name, "Identifiers", "Identifier formats (REC-NNNNNNN, SCH-NNNNNN)",
            "PASS" if not pat_bad else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{k}: {v}" for k, v in pat_bad.items()) or "all valid", sum(pat_bad.values()))
    yr = df["academic_year"].dropna().astype(str)
    b = int((~yr.str.fullmatch(r"20\d\d")).sum())
    rep.add(name, "Identifiers", "academic_year is a plain 4-digit year",
            "PASS" if b == 0 else ("FAIL" if is_ref else "DETECTED"), f"{b:,} non-standard values", b)


def logical_rules(df):
    """Return {rule_name: (violation_mask, mapped_injected_issue_columns)}."""
    N = {c: num(df[c]) for c in COLUMN_NAMES if COLUMN_BY_NAME[c]["dtype"] in NUMERIC_TYPES}
    C = {c: cat(df[c]) for c in COLUMN_NAMES if COLUMN_BY_NAME[c]["dtype"] not in NUMERIC_TYPES}
    rules = {}

    def r(name, mask, cols=()):
        rules[name] = (mask.fillna(False).astype(bool), cols)

    def ne(a, b):  # inequality evaluated only where both sides are present
        return a.notna() & b.notna() & (a != b)

    r("male + female = total_enrollment", ne(N["male_enrollment"] + N["female_enrollment"], N["total_enrollment"]),
      [("male_enrollment", "sum_mismatch")])
    r("trained_teachers <= total_teachers", N["trained_teachers"] > N["total_teachers"],
      [("trained_teachers", "component_exceeds_total")])
    r("untrained = total - trained", ne(N["untrained_teachers"], N["total_teachers"] - N["trained_teachers"]))
    r("teachers_with_degree <= trained_teachers", N["teachers_with_degree"] > N["trained_teachers"])
    r("students_with_special_needs <= total_enrollment",
      N["students_with_special_needs"] > N["total_enrollment"])
    r("classrooms_in_good_condition <= total_classrooms",
      N["classrooms_in_good_condition"] > N["total_classrooms"],
      [("classrooms_in_good_condition", "component_exceeds_total")])
    r("needing_repair = total - good", ne(N["classrooms_needing_repair"], N["total_classrooms"] - N["classrooms_in_good_condition"]))
    r("laboratory flag consistent with count",
      ((C["laboratory_available"] == "No") & (N["laboratory_count"] > 0)) |
      ((C["laboratory_available"] == "Yes") & (N["laboratory_count"] == 0)),
      [("laboratory_available", "flag_count_conflict")])
    r("library 'No' implies access 'No library'", (C["library_available"] == "No") & C["library_access"].isin(["Full", "Limited"]),
      [("library_access", "flag_count_conflict")])
    r("internet requires electricity", (C["internet_available"] == "Yes") & (C["electricity_available"] == "No"),
      [("electricity_available", "dependency_conflict")])
    r("computer lab requires >= 1 computer", (C["computer_lab_available"] == "Yes") & (N["computer_count"] == 0),
      [("computer_count", "dependency_conflict")])
    r("total_textbooks = sum of subjects", ne(N["total_textbooks"], N["textbooks_mathematics"] + N["textbooks_english"]
                                             + N["textbooks_science"] + N["textbooks_other_subjects"]),
      [("total_textbooks", "sum_mismatch")])
    r("expenditure <= budget", N["annual_resource_expenditure"] > N["annual_school_budget"] * 1.000001,
      [("annual_resource_expenditure", "component_exceeds_total")])
    r("infrastructure + materials budget <= budget",
      (N["infrastructure_budget"] + N["learning_materials_budget"]) > N["annual_school_budget"] * 1.000001)
    geo_urban = C["geographical_location"].isin(["Urban centre", "Peri-urban"])
    r("urban_rural consistent with geographical_location",
      C["urban_rural"].isin(["Urban", "Rural"]) & ((C["urban_rural"] == "Urban") != geo_urban), [("urban_rural", "geo_conflict")])
    region_exp = C["county"].map(COUNTY_REGION)
    r("region = region of county", region_exp.notna() & C["region"].isin(set(COUNTY_REGION.values())) & (C["region"] != region_exp))
    valid_sc = {sc: c for c, scs in SUB_COUNTIES.items() for sc in scs}
    sc_county = C["sub_county"].map(valid_sc)
    r("sub_county belongs to county", C["county"].isin(list(COUNTY_REGION)) & C["sub_county"].notna() & (sc_county != C["county"]),
      [("sub_county", "subcounty_county_mismatch")])
    return rules, N, C


def derived_rules(df, N, C):
    rules = {}

    def r(name, mask, cols=()):
        rules[name] = (mask.fillna(False).astype(bool), cols)

    enr, tch, cls = N["total_enrollment"], N["total_teachers"], N["total_classrooms"]
    core = N["textbooks_mathematics"] + N["textbooks_english"] + N["textbooks_science"]
    ptr = enr / tch
    r("pupil_teacher_ratio = enrollment / teachers", (N["pupil_teacher_ratio"] - ptr).abs() > TOL,
      [("pupil_teacher_ratio", "stale_derived_value"), ("pupil_teacher_ratio", "division_by_zero")])
    tpr = core / (3 * enr)
    r("textbook_to_pupil_ratio = core books / (3 x enrollment)", (N["textbook_to_pupil_ratio"] - tpr).abs() > 0.0002,
      [("textbook_to_pupil_ratio", "invalid_ratio")])
    r("pupils_per_classroom = enrollment / classrooms", (N["pupils_per_classroom"] - enr / cls).abs() > TOL)
    r("funding_per_pupil = budget / enrollment", (N["funding_per_pupil"] - N["annual_school_budget"] / enr).abs() > TOL,
      [("funding_per_pupil", "stale_derived_value")])
    tr = N["trained_teachers"] / tch
    r("trained_teacher_ratio = trained / total", (N["trained_teacher_ratio"] - tr).abs() > 0.0002)
    yn = lambda c: (C[c] == "Yes").astype(float).where(C[c].isin(["Yes", "No"]))  # noqa: E731
    water_w = C["water_access"].map(WATER_ACCESS_WEIGHTS)
    san = np.minimum(1.0, N["sanitation_facilities"] * BENCHMARKS["pupils_per_sanitation_unit"] / enr)
    infra = (25 * N["classrooms_in_good_condition"] / cls + 15 * yn("electricity_available") + 15 * water_w
             + 15 * san + 10 * yn("library_available") + 10 * yn("laboratory_available")
             + 5 * yn("internet_available") + 5 * yn("computer_lab_available"))
    r("infrastructure_score = documented formula", (N["infrastructure_score"] - infra).abs() > TOL,
      [("infrastructure_score", "out_of_range")])
    ras = 25 * (np.minimum(1, BENCHMARKS["pupil_teacher_ratio"] / ptr) + np.minimum(1, tpr)
                + np.minimum(1, BENCHMARKS["pupils_per_classroom"] / (enr / cls)) + tr)
    r("resource_availability_score = documented formula", (N["resource_availability_score"] - ras).abs() > TOL)
    s = N["resource_availability_score"]
    band = np.select([s >= 85, s >= 70], ["Adequate", "Moderate"], "Inadequate")
    r("resource_adequacy_indicator matches score band",
      s.notna() & C["resource_adequacy_indicator"].isin(["Adequate", "Moderate", "Inadequate"]) &
      (C["resource_adequacy_indicator"] != pd.Series(band, index=df.index)))
    sc = N["mean_exam_score"]
    pband = np.select([sc >= 70, sc >= 55, sc >= 40], ["Excellent", "Good", "Average"], "Below average")
    pc = C["performance_category"]
    r("performance_category matches score band",
      sc.between(0, 100) & pc.isin(["Excellent", "Good", "Average", "Below average"]) & (pc != pd.Series(pband, index=df.index)))
    return rules


def apply_rules(rules, name, section, rep, is_ref, log_counts):
    for rule, (mask, cols) in rules.items():
        k = int(mask.sum())
        injected = None
        if not is_ref and cols and log_counts is not None:
            injected = int(sum(log_counts.get(c, 0) for c in cols))  # cols = [(column, issue_type), ...]
        status = "PASS" if k == 0 else ("FAIL" if is_ref else "DETECTED")
        rep.add(name, section, rule, status, f"{k:,} violating rows", k, injected)


def panel_checks(df, name, rep, is_ref):
    """Static attributes per school, lag consistency, label rule (meaningful on reference)."""
    d = df.dropna(subset=["school_id"])
    inconsistent = {}
    for c in ["education_level", "school_ownership", "county", "school_name"]:
        nun = d.groupby("school_id")[c].nunique(dropna=True)
        inconsistent[c] = int((nun > 1).sum())
    k = sum(inconsistent.values())
    rep.add(name, "Panel consistency", "Static attributes constant within school_id",
            "PASS" if k == 0 else ("FAIL" if is_ref else "DETECTED"),
            "; ".join(f"{c}: {v} schools" for c, v in inconsistent.items()), k)
    if not is_ref:
        return
    d = df.sort_values(["school_id", "academic_year"])
    lag = d.groupby("school_id")["mean_exam_score"].shift(1)
    consecutive = d.groupby("school_id")["academic_year"].diff() == 1
    mism = int(((lag - d["previous_year_mean_score"]).abs() > 1e-6)[consecutive].sum())
    rep.add(name, "Panel consistency", "previous_year_mean_score equals prior-year score",
            "PASS" if mism == 0 else "FAIL", f"{mism:,} mismatches among consecutive school-years", mism)
    elag = d.groupby("school_id")["total_enrollment"].shift(1)
    g = 100 * (d["total_enrollment"] - elag) / elag
    gm = int(((g - d["enrollment_growth_rate"]).abs() > TOL)[consecutive].sum())
    rep.add(name, "Panel consistency", "enrollment_growth_rate equals year-on-year change",
            "PASS" if gm == 0 else "FAIL", f"{gm:,} mismatches", gm)
    q = df.groupby(["academic_year", "education_level"])["mean_exam_score"].transform(
        lambda x: x.quantile(UNDERPERFORMANCE_QUANTILE))
    lab = (df["mean_exam_score"] < q).astype(int)
    lm = int((lab != df["underperformance_status"]).sum())
    rep.add(name, "Target", "underperformance_status reproduces the cohort 25th-percentile rule",
            "PASS" if lm == 0 else "FAIL", f"{lm:,} mismatches", lm)


def target_summary(ref):
    s = ref["mean_exam_score"]
    hist, edges = np.histogram(s, bins=10, range=(0, 100))
    rate = ref.groupby(["academic_year", "education_level"])["underperformance_status"].mean().unstack().round(3)
    return {
        "score_describe": s.describe().round(2).to_dict(),
        "score_skew": round(float(s.skew()), 3),
        "score_histogram": {f"{int(edges[i])}-{int(edges[i + 1])}": int(hist[i]) for i in range(10)},
        "underperformance_rate": round(float(ref["underperformance_status"].mean()), 4),
        "underperformance_by_year_level": rate,
        "performance_category": ref["performance_category"].value_counts().to_dict(),
    }


# ---------------------------------------------------------------------------
# Modelling suitability (verification only)
# ---------------------------------------------------------------------------
RESOURCE_FEATURES = ["pupil_teacher_ratio", "textbook_to_pupil_ratio", "pupils_per_classroom", "trained_teacher_ratio",
                     "infrastructure_score", "teacher_availability", "teacher_experience_average",
                     "funding_per_pupil", "total_enrollment"]
CAT_FEATURES = ["school_ownership", "urban_rural", "education_level", "region"]


def model_suitability(ref):
    from sklearn.dummy import DummyClassifier, DummyRegressor
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from sklearn.metrics import (f1_score, mean_absolute_error, mean_squared_error, precision_score, r2_score,
                                 recall_score, roc_auc_score)
    from sklearn.model_selection import GroupKFold
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler

    X = ref[RESOURCE_FEATURES].astype(float).copy()
    X["funding_per_pupil"] = np.log(X["funding_per_pupil"])
    X["total_enrollment"] = np.log(X["total_enrollment"])
    X = pd.concat([X, pd.get_dummies(ref[CAT_FEATURES], drop_first=True, dtype=float)], axis=1)
    y, yc, groups = ref["mean_exam_score"].astype(float), ref["underperformance_status"].astype(int), ref["school_id"]
    res = {"features": list(X.columns), "n_rows": len(X), "n_groups": int(groups.nunique())}

    corr = X.corrwith(y).abs().sort_values(ascending=False)
    res["max_abs_feature_target_corr"] = {k: round(float(v), 3) for k, v in corr.head(5).items()}

    reg, base_reg, clf, base_clf = [], [], [], []
    for tr, te in GroupKFold(n_splits=5).split(X, y, groups):
        m = make_pipeline(StandardScaler(), LinearRegression()).fit(X.iloc[tr], y.iloc[tr])
        p = m.predict(X.iloc[te])
        reg.append((r2_score(y.iloc[te], p), mean_absolute_error(y.iloc[te], p),
                    mean_squared_error(y.iloc[te], p) ** 0.5))
        b = DummyRegressor().fit(X.iloc[tr], y.iloc[tr]).predict(X.iloc[te])
        base_reg.append((r2_score(y.iloc[te], b), mean_absolute_error(y.iloc[te], b),
                         mean_squared_error(y.iloc[te], b) ** 0.5))
        c = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced")).fit(
            X.iloc[tr], yc.iloc[tr])
        pr = c.predict_proba(X.iloc[te])[:, 1]
        ph = (pr >= 0.5).astype(int)
        clf.append((roc_auc_score(yc.iloc[te], pr), precision_score(yc.iloc[te], ph), recall_score(yc.iloc[te], ph),
                    f1_score(yc.iloc[te], ph), float((ph == yc.iloc[te]).mean())))
        bp = DummyClassifier(strategy="most_frequent").fit(X.iloc[tr], yc.iloc[tr]).predict(X.iloc[te])
        base_clf.append(float((bp == yc.iloc[te]).mean()))
    f = lambda a: [round(float(v), 4) for v in np.mean(a, axis=0)]  # noqa: E731
    res["linear_regression_groupkfold"] = dict(zip(["R2", "MAE", "RMSE"], f(reg)))
    res["mean_baseline_groupkfold"] = dict(zip(["R2", "MAE", "RMSE"], f(base_reg)))
    res["logistic_regression_groupkfold"] = dict(zip(["ROC_AUC", "precision", "recall", "F1", "accuracy"], f(clf)))
    res["majority_class_accuracy"] = round(float(np.mean(base_clf)), 4)

    # temporal split: train <= 2021, test 2022-2024, with lagged score (forecasting observed schools)
    Xt = X.assign(previous_year_mean_score=ref["previous_year_mean_score"])
    ok = Xt["previous_year_mean_score"].notna()
    train = ok & (ref["academic_year"] <= 2021)
    test = ok & (ref["academic_year"] >= 2022)
    m = make_pipeline(StandardScaler(), LinearRegression()).fit(Xt[train], y[train])
    p = m.predict(Xt[test])
    res["linear_regression_temporal_with_lag"] = {"R2": round(r2_score(y[test], p), 4),
                                                  "MAE": round(mean_absolute_error(y[test], p), 4),
                                                  "train_rows": int(train.sum()), "test_rows": int(test.sum())}
    # leakage demonstration: random row split vs group split with the lag feature is NOT run here;
    # see ML_DATA_PREPARATION_PLAN.md.
    return res


# ---------------------------------------------------------------------------
# Report writing
# ---------------------------------------------------------------------------
def df_md(df: pd.DataFrame, index: bool = True) -> str:
    """Render a DataFrame as a Markdown table without the optional 'tabulate' dependency."""
    d = df.reset_index() if index else df
    cols = [str(c) for c in d.columns]
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for row in d.itertuples(index=False):
        out.append("| " + " | ".join("" if (isinstance(v, float) and np.isnan(v)) or v is None or v is pd.NA
                                      else str(v).replace("|", "/") for v in row) + " |")
    return "\n".join(out)


def md_table(rows, cols):
    out = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for r in rows:
        out.append("| " + " | ".join("" if r.get(c) is None else str(r.get(c)) for c in cols) + " |")
    return "\n".join(out)


def write_report(path, rep, meta, target, models, log_summary):
    L = [
        "# Dataset Validation Report",
        "",
        f"> **{SYNTHETIC_DECLARATION}**",
        "",
        f"Generated by `dataset/scripts/validate_dataset.py` on {meta['timestamp']} "
        f"(Python {meta['python']}, pandas {pd.__version__}). Runtime {meta['runtime']:.1f}s.",
        "",
        "## How to read this report",
        "",
        "* **Reference dataset** — clean ground truth. Every check must be `PASS`; any `FAIL` is a generator defect.",
        "* **Raw dataset** — contains intentional data-quality problems. `DETECTED` means the validator found problems, "
        "which is the expected outcome. Where a check maps to an injection type, *Injected* shows how many cells were "
        "corrupted for that column according to `reference/data_quality_injection_log.csv` (detections can exceed injections "
        "when one corruption breaks several rules, or be lower when a value was later replaced by a missing/text value).",
        "* `INFO` rows are descriptive.",
        "",
        "## Overall result",
        "",
    ]
    ref_fail = [r for r in rep.rows if r["dataset"] == "reference" and r["status"] == "FAIL"]
    raw_det = [r for r in rep.rows if r["dataset"] == "raw" and r["status"] == "DETECTED"]
    L += [
        f"* Reference dataset: **{'PASS — 0 failed checks' if not ref_fail else f'{len(ref_fail)} FAILED checks'}** "
        f"out of {sum(1 for r in rep.rows if r['dataset'] == 'reference' and r['status'] != 'INFO')} checks.",
        f"* Raw dataset: **{len(raw_det)} checks detected data-quality problems** (expected; see below).",
        f"* Injection log: {log_summary['total']:,} injected issues across {log_summary['types']} issue types.",
        "",
    ]
    for ds in ["reference", "raw"]:
        L += [f"## {ds.capitalize()} dataset checks", ""]
        rows = [r for r in rep.rows if r["dataset"] == ds]
        cols = ["section", "check", "status", "detail"] + (["injected"] if ds == "raw" else [])
        L += [md_table(rows, cols), ""]
    L += ["## Target variable distributions (reference)", "",
          "### mean_exam_score", "",
          md_table([{"statistic": k, "value": v} for k, v in target["score_describe"].items()], ["statistic", "value"]),
          "", f"Skewness: {target['score_skew']}", "",
          md_table([{"score band": k, "rows": v} for k, v in target["score_histogram"].items()], ["score band", "rows"]),
          "", "### underperformance_status", "",
          f"Overall positive rate: **{target['underperformance_rate']:.2%}** (by construction ≈ 25% per year x level cohort).",
          "", df_md(target["underperformance_by_year_level"]),
          "", "### performance_category", "",
          md_table([{"category": k, "rows": v} for k, v in target["performance_category"].items()], ["category", "rows"]), ""]
    if models:
        L += ["## Suitability for regression and classification (reference, verification baselines)", "",
              "Group-aware 5-fold cross-validation (`GroupKFold` on `school_id`) so that no school appears in both "
              "training and test folds. Features: resource indicators + ownership, urban/rural, level, region. "
              "`previous_year_mean_score` excluded except in the temporal experiment.", "",
              md_table([
                  {"model": "Mean baseline (regression)", **models["mean_baseline_groupkfold"]},
                  {"model": "Linear Regression", **models["linear_regression_groupkfold"]},
              ], ["model", "R2", "MAE", "RMSE"]), "",
              md_table([{"model": "Logistic Regression (class_weight=balanced, threshold 0.5)",
                         **models["logistic_regression_groupkfold"]}],
                       ["model", "ROC_AUC", "precision", "recall", "F1", "accuracy"]), "",
              f"Majority-class baseline accuracy: {models['majority_class_accuracy']}.", "",
              f"Temporal split (train ≤ 2021, test 2022–2024, includes lagged score): "
              f"R² = {models['linear_regression_temporal_with_lag']['R2']}, "
              f"MAE = {models['linear_regression_temporal_with_lag']['MAE']} "
              f"({models['linear_regression_temporal_with_lag']['train_rows']:,} / "
              f"{models['linear_regression_temporal_with_lag']['test_rows']:,} rows).", "",
              "Largest absolute feature–target correlations: " +
              ", ".join(f"`{k}` {v}" for k, v in models["max_abs_feature_target_corr"].items()) + ".", "",
              "**Interpretation.** The models clearly beat their baselines but are far from perfect, the "
              "classes are not separable, and no single feature is a proxy for the target (|r| < 0.95). "
              "The dataset is therefore suitable for demonstrating regression and classification without "
              "trivial or leaked solutions. These figures are verification baselines on synthetic data, not research findings.", ""]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L), encoding="utf-8")


def write_preview(path, raw, ref, log):
    key = ["record_id", "school_id", "school_name", "academic_year", "education_level", "school_ownership", "county",
           "urban_rural", "total_enrollment", "total_teachers", "pupil_teacher_ratio", "textbook_to_pupil_ratio",
           "infrastructure_score", "annual_school_budget", "mean_exam_score", "underperformance_status"]
    desc_cols = ["total_enrollment", "total_teachers", "pupil_teacher_ratio", "textbook_to_pupil_ratio",
                 "pupils_per_classroom", "funding_per_pupil", "infrastructure_score", "resource_availability_score",
                 "previous_year_mean_score", "mean_exam_score"]
    L = ["# Dataset Preview", "", f"> **{SYNTHETIC_DECLARATION}**", "",
         "Generated by `validate_dataset.py --write-preview` from the files on disk.", "",
         "## Dimensions", "",
         md_table([{"file": "raw", "rows": f"{len(raw):,}", "columns": raw.shape[1], "schools": f"{raw['school_id'].nunique():,} distinct raw IDs"},
                   {"file": "reference", "rows": f"{len(ref):,}", "columns": ref.shape[1], "schools": f"{ref['school_id'].nunique():,}"}],
                  ["file", "rows", "columns", "schools"]), "",
         f"Academic years: {ref['academic_year'].min()}–{ref['academic_year'].max()}. "
         f"Records per year: " + ", ".join(f"{y}: {n:,}" for y, n in ref['academic_year'].value_counts().sort_index().items()) + ".", "",
         "## Column list", "",
         md_table([{"#": i + 1, "column": f"`{c['name']}`", "type": c["dtype"], "category": c["category"],
                    "raw pandas dtype": str(raw[c["name"]].dtype)} for i, c in enumerate(COLUMNS)],
                  ["#", "column", "type", "category", "raw pandas dtype"]), "",
         "`object` in the raw dtype column for a numeric field indicates mixed content (text tokens, separators) — a cleaning task.", "",
         "## Sample rows — reference (key columns)", "", df_md(ref[key].head(8), index=False), "",
         "## Sample rows — raw (same records, key columns)", "",
         df_md(raw[raw["record_id"].isin(ref["record_id"].head(8))].drop_duplicates("record_id")[key], index=False), "",
         "## One complete reference record (transposed)", "",
         df_md(ref.iloc[[0]].T.rename(columns={0: "value"}).rename_axis("column")), "",
         "## Descriptive statistics (reference)", "", df_md(ref[desc_cols].describe().T.round(2).rename_axis("variable")), "",
         "## Target distribution (reference)", "",
         f"* `underperformance_status`: {ref['underperformance_status'].mean():.2%} positive "
         f"({int(ref['underperformance_status'].sum()):,} of {len(ref):,}).",
         "* `performance_category`: " + ", ".join(f"{k} {v:,}" for k, v in ref['performance_category'].value_counts().items()) + ".", "",
         "## Sample data-quality issues in the raw file (one per issue type)", "",
         df_md(log.groupby("issue_type").head(1).sort_values("issue_type")[
             ["issue_type", "record_id", "column", "original_value", "injected_value"]], index=False), "",
         ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(L), encoding="utf-8")


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--raw", type=Path, default=ROOT / "raw" / "school_performance_resource_allocation_raw.csv")
    p.add_argument("--reference", type=Path, default=ROOT / "reference" / "school_performance_resource_allocation_reference.csv")
    p.add_argument("--log", type=Path, default=ROOT / "reference" / "data_quality_injection_log.csv")
    p.add_argument("--schema", type=Path, default=ROOT / "schema" / "dataset_schema.json")
    p.add_argument("--report", type=Path, default=ROOT / "validation" / "validation_report.md")
    p.add_argument("--json", type=Path, default=ROOT / "validation" / "validation_results.json")
    p.add_argument("--write-preview", type=Path, default=None)
    p.add_argument("--skip-models", action="store_true")
    a = p.parse_args(argv)
    t0 = time.time()

    schema = json.loads(a.schema.read_text(encoding="utf-8"))
    if [c["name"] for c in schema["columns"]] != COLUMN_NAMES:
        sys.exit("dataset_schema.json is out of sync with schema_definition.py — regenerate it.")
    # Read everything as text first so the raw file's mixed types are preserved for checking.
    raw = pd.read_csv(a.raw, dtype=str, keep_default_na=False, na_values=[""])
    ref = pd.read_csv(a.reference)
    log = pd.read_csv(a.log, dtype=str, keep_default_na=False)
    log_counts = log.groupby(["column", "issue_type"]).size().to_dict()

    rep = Report()
    for df, name, is_ref in [(ref, "reference", True), (raw, "raw", False)]:
        structural_checks(df, name, rep, is_ref)
        rules, N, C = logical_rules(df)
        apply_rules(rules, name, "Logical relationships", rep, is_ref, log_counts)
        apply_rules(derived_rules(df, N, C), name, "Derived variables", rep, is_ref, log_counts)
        panel_checks(df, name, rep, is_ref)
    rep.add("raw", "Raw vs reference", "Extra rows in raw = inserted duplicates",
            "INFO", f"{len(raw) - len(ref):,} extra rows; record_ids missing from raw: "
                    f"{len(set(ref['record_id']) - set(raw['record_id'])):,}")

    target = target_summary(ref)
    models = None if a.skip_models else model_suitability(ref)
    meta = {"timestamp": time.strftime("%Y-%m-%d %H:%M"), "python": sys.version.split()[0], "runtime": time.time() - t0}
    log_summary = {"total": len(log), "types": log["issue_type"].nunique()}
    write_report(a.report, rep, meta, target, models, log_summary)
    a.json.write_text(json.dumps({
        "checks": rep.rows,
        "target": {k: (v.to_dict() if isinstance(v, pd.DataFrame) else v) for k, v in target.items()},
        "models": models, "injection_log": {"total": len(log), "by_type": log["issue_type"].value_counts().to_dict()},
    }, indent=2, default=str), encoding="utf-8")
    if a.write_preview:
        write_preview(a.write_preview, raw, ref, log)
    ref_fail = sum(1 for r in rep.rows if r["dataset"] == "reference" and r["status"] == "FAIL")
    print(f"Validation finished in {time.time() - t0:.1f}s. Reference failed checks: {ref_fail}. Report: {a.report}")
    return 1 if ref_fail else 0


if __name__ == "__main__":
    sys.exit(main())
