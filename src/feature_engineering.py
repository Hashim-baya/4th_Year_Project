"""Shared feature construction and preprocessing for the SPRAAS data-science notebooks.

Moved unchanged in behaviour from notebook 04 (``04_feature_engineering.ipynb``, commit c2191ab) so that
notebook 04 and the modelling notebooks use one definition. Every function here is either

* **row-wise and deterministic** (``derive_features``, ``infrastructure_components``,
  ``infrastructure_score_from_components``): each value depends only on its own row, so it may be applied before
  splitting; or
* an **unfitted** scikit-learn design (``GroupMedianCentering``, ``build_preprocessor``): its parameters are learned
  only when ``.fit`` is called on the training rows of a fold, inside a model pipeline.

All data are synthetic. Nothing here reads or writes files.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.decomposition import PCA
from sklearn.impute import MissingIndicator, SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

# --------------------------------------------------------------------------------------------------------------
# Feature lists of the approved core design (notebook 04, Section 12)
# --------------------------------------------------------------------------------------------------------------
NUM_WITH_INDICATOR = ["teacher_experience_average", "teacher_availability"]      # > 2% missing: median + indicator
NUM_PLAIN = ["log_pupil_teacher_ratio", "textbook_to_pupil_ratio", "log_pupils_per_classroom", "trained_teacher_ratio",
             "infrastructure_score", "log_total_enrollment"]                     # <= 2% missing: median only
FUNDING = ["log_funding_per_pupil"]                                              # centred within level x ownership
BINARY = ["funding_per_pupil_unverified"]
NOMINAL = ["school_ownership", "education_level", "geographical_location", "region"]
YEAR = ["academic_year"]
CORE = NUM_WITH_INDICATOR + NUM_PLAIN + FUNDING + BINARY + NOMINAL + YEAR
FUNDING_GROUPS = ("education_level", "school_ownership")

# Columns that may never be predictors (notebook 04, Section 5)
IDENTIFIERS = ["record_id", "record_provenance", "school_id", "school_name"]
TARGET_COLS = ["mean_exam_score", "underperformance_status"]
TARGET_DERIVED = ["performance_category"]            # a band of the current score
QB_ONLY = ["previous_year_mean_score", "is_new_school"]
TIMING = ["annual_resource_expenditure"]
NEVER = IDENTIFIERS + TARGET_COLS + TARGET_DERIVED + ["sub_county", "resource_adequacy_indicator", "split", "cv_fold"]

# Components of infrastructure_score (schema definition) in the order notebook 04 uses them
FACILITY_YES_NO = ["electricity_available", "library_available", "laboratory_available", "internet_available",
                   "computer_lab_available"]
FACILITY_COMPONENTS = (["good_classroom_share"] + [c + "_flag" for c in FACILITY_YES_NO]
                       + ["water_weight", "sanitation_adequacy"])
# Schema weights of infrastructure_score (dataset_schema.json, column infrastructure_score); they sum to 100.
INFRA_WEIGHTS = {"good_classroom_share": 25, "electricity_available_flag": 15, "water_weight": 15,
                 "sanitation_adequacy": 15, "library_available_flag": 10, "laboratory_available_flag": 10,
                 "internet_available_flag": 5, "computer_lab_available_flag": 5}


# --------------------------------------------------------------------------------------------------------------
# Row-wise features
# --------------------------------------------------------------------------------------------------------------
def derive_features(frame: pd.DataFrame) -> tuple[pd.DataFrame, dict]:
    """Row-wise, deterministic features: every value depends only on its own row, so nothing is learned from
    other rows and the function can be applied before splitting without leakage. Zero or negative denominators
    (and non-positive values under a logarithm) give NaN, never +/-inf, and are counted."""
    f = lambda c: frame[c].astype("float64")
    warnings_count = {}

    def safe_log(x, name):
        bad = x <= 0
        warnings_count[name] = int(bad.sum())
        return np.log(x.where(~bad))

    def safe_div(num, den, name):
        bad = den <= 0
        warnings_count[name] = int(bad.sum())
        return num / den.where(~bad)

    out = pd.DataFrame(index=frame.index)
    out["log_pupil_teacher_ratio"] = safe_log(f("pupil_teacher_ratio"), "log_pupil_teacher_ratio")
    out["log_pupils_per_classroom"] = safe_log(f("pupils_per_classroom"), "log_pupils_per_classroom")
    out["log_funding_per_pupil"] = safe_log(f("funding_per_pupil"), "log_funding_per_pupil")
    out["log_total_enrollment"] = safe_log(f("total_enrollment"), "log_total_enrollment")
    # funding_per_pupil can be checked only when the budget it was computed from is present.
    recomputed = (f("annual_school_budget") / f("total_enrollment")).round(2)
    verified = frame["annual_school_budget"].notna() & ((recomputed - f("funding_per_pupil")).abs() <= 0.011)
    out["funding_per_pupil_unverified"] = (~verified).astype("int64")
    out["special_needs_share"] = safe_div(f("students_with_special_needs"), f("total_enrollment"), "special_needs_share")
    out["female_share"] = safe_div(f("female_enrollment"), f("total_enrollment"), "female_share")
    out["degree_share"] = safe_div(f("teachers_with_degree"), f("total_teachers"), "degree_share")
    out["good_classroom_share"] = safe_div(f("classrooms_in_good_condition"), f("total_classrooms"), "good_classroom_share")
    return out, warnings_count


def infrastructure_components(frame: pd.DataFrame, water_weights: dict) -> pd.DataFrame:
    """The eight row-wise components of infrastructure_score (schema formula): good-classroom share, five Yes/No
    facility flags (1.0/0.0), the schema water weight of water_access (NaN if missing) and sanitation adequacy
    min(1, 30 * sanitation / enrolment)."""
    f = lambda c: frame[c].astype("float64")
    out = pd.DataFrame(index=frame.index)
    out["good_classroom_share"] = f("classrooms_in_good_condition") / f("total_classrooms").where(f("total_classrooms") > 0)
    for c in FACILITY_YES_NO:
        out[c + "_flag"] = (frame[c] == "Yes").astype(float)
    out["water_weight"] = frame["water_access"].map(water_weights).astype("float64")
    out["sanitation_adequacy"] = np.minimum(1, 30 * f("sanitation_facilities") / f("total_enrollment"))
    return out[FACILITY_COMPONENTS]


def infrastructure_score_from_components(components: pd.DataFrame, weights: dict | None = None) -> pd.Series:
    """Weighted sum of the components (default: the schema weights, giving the stored 0-100 score). A row with any
    missing component gives NaN."""
    weights = INFRA_WEIGHTS if weights is None else weights
    return sum(w * components[c] for c, w in weights.items())


# --------------------------------------------------------------------------------------------------------------
# Leakage guard
# --------------------------------------------------------------------------------------------------------------
def leakage_violations(columns, scenario: str = "Q-A") -> list:
    """Return every column that may not be a predictor in this scenario (empty list = clean)."""
    banned = set(NEVER) | set(TIMING) | (set(QB_ONLY) if scenario == "Q-A" else set())
    bad = [c for c in columns if c in banned]
    # Any column whose name refers to the current score or its bands is banned too (the two resource scores are not).
    bad += [c for c in columns if any(k in c for k in ("exam_score", "performance", "relative_score", "cohort"))
            and c not in bad and not (scenario == "Q-B" and c == "previous_year_mean_score")]
    return bad


# --------------------------------------------------------------------------------------------------------------
# Fitted (in-fold) transformations
# --------------------------------------------------------------------------------------------------------------
class GroupMedianCentering(BaseEstimator, TransformerMixin):
    """Subtract from `value_col` the median of `value_col` among the FIT rows of the same group (e.g. level x
    ownership). Groups unseen at fit time use the overall fit median; a missing value becomes 0 (its group median)."""
    def __init__(self, value_col="log_funding_per_pupil", group_cols=FUNDING_GROUPS):
        self.value_col, self.group_cols = value_col, group_cols

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.group_medians_ = X.groupby(list(self.group_cols))[self.value_col].median()
        self.overall_median_ = float(X[self.value_col].median())
        return self

    def transform(self, X):
        X = pd.DataFrame(X)
        keys = pd.MultiIndex.from_frame(X[list(self.group_cols)])
        med = self.group_medians_.reindex(keys).to_numpy(float)
        med = np.where(np.isnan(med), self.overall_median_, med)
        out = X[self.value_col].to_numpy(float) - med
        return np.nan_to_num(out, nan=0.0).reshape(-1, 1)

    def get_feature_names_out(self, input_features=None):
        return np.array([self.value_col + "_centred"])


def model_input_columns(num_with_indicator=NUM_WITH_INDICATOR, num_plain=NUM_PLAIN, funding=FUNDING,
                        binary=BINARY, nominal=NOMINAL, year=YEAR, pca_columns=()) -> list:
    """The raw input columns a preprocessor built with the same arguments needs, in a fixed order."""
    return list(dict.fromkeys(list(num_with_indicator) + list(num_plain) + list(funding) + list(binary)
                              + list(nominal) + list(year) + list(pca_columns)))


def to_model_frame(frame: pd.DataFrame, columns=None, nominal=NOMINAL, year=YEAR) -> pd.DataFrame:
    """Select the raw inputs of the pipeline with plain dtypes (Int64 -> float, str -> object with NaN, year -> int).
    Default columns: the core design."""
    cols = model_input_columns() if columns is None else list(columns)
    out = frame[cols].copy()
    for c in cols:
        if c in nominal:
            out[c] = out[c].astype(object).where(out[c].notna(), np.nan)
        else:
            out[c] = out[c].astype("int64" if c in year else "float64")
    return out


def build_preprocessor(num_with_indicator=NUM_WITH_INDICATOR, num_plain=NUM_PLAIN, funding=FUNDING,
                       centre_funding: bool = True, binary=BINARY, nominal=NOMINAL, year=YEAR,
                       pca_columns=(), pca_name: str = "pca") -> ColumnTransformer:
    """Unfitted preprocessing design. Every parameter (medians, scaling moments, group medians, category lists,
    principal components) is learned by .fit() on the training rows of a fold, inside the model pipeline.
    The defaults reproduce notebook 04's core design exactly; the arguments exist for its documented alternatives."""
    numeric = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
    if centre_funding:
        funding_block = Pipeline([("centre", GroupMedianCentering(value_col=funding[0])), ("scale", StandardScaler())])
        funding_cols = list(funding) + list(FUNDING_GROUPS)
    else:
        funding_block = Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler())])
        funding_cols = list(funding)
    nominal_block = Pipeline([("impute", SimpleImputer(strategy="constant", fill_value="Unknown")),
                              ("onehot", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False))])
    blocks = [
        ("num", numeric, list(num_with_indicator) + list(num_plain)),
        ("missing", MissingIndicator(features="all"), list(num_with_indicator)),
        ("funding", funding_block, funding_cols),
        ("binary", "passthrough", list(binary)),
        ("nominal", nominal_block, list(nominal)),
    ]
    if year:
        blocks.append(("year", OneHotEncoder(drop="first", handle_unknown="ignore", sparse_output=False), list(year)))
    if pca_columns:
        blocks.append((pca_name, Pipeline([("impute", SimpleImputer(strategy="median")), ("scale", StandardScaler()),
                                           ("pca", PCA(n_components=1)), ("rescale", StandardScaler())]),
                       list(pca_columns)))
    blocks = [b for b in blocks if b[2]]          # drop empty blocks (e.g. no indicator columns)
    return ColumnTransformer(blocks, remainder="drop", verbose_feature_names_out=True)


# --------------------------------------------------------------------------------------------------------------
# Documented alternatives of notebook 04 (sensitivity analyses of notebooks 05 and 06)
# --------------------------------------------------------------------------------------------------------------
DESIGN_KEYS = ("num_with_indicator", "num_plain", "funding", "binary", "nominal", "year", "pca_columns")
RESOURCE_PARTS = ["log_pupil_teacher_ratio", "textbook_to_pupil_ratio", "log_pupils_per_classroom", "trained_teacher_ratio"]


def _cap_tpr(f2):
    f2["textbook_to_pupil_ratio"] = np.minimum(f2["textbook_to_pupil_ratio"], 1.2)


def _unverified_missing(f2):
    f2.loc[f2["funding_per_pupil_unverified"] == 1, "log_funding_per_pupil"] = np.nan


def _equal_weight_infra(f2):
    f2["infrastructure_score"] = infrastructure_score_from_components(
        f2[FACILITY_COMPONENTS], {c: 100 / 8 for c in FACILITY_COMPONENTS})


def sensitivity_variants() -> dict:
    """name -> (build_preprocessor keyword arguments, row-wise mutation or None). Each changes ONE documented
    aspect of the core design. The facility-component variants need the columns of infrastructure_components()."""
    swap = lambda old, new: [new if c == old else c for c in NUM_PLAIN]
    no_infra = [c for c in NUM_PLAIN if c != "infrastructure_score"]
    return {
        "Composite resource score (Option A) instead of the four ratios": (dict(num_plain=[c for c in NUM_PLAIN if c not in RESOURCE_PARTS] + ["resource_availability_score"]), None),
        "Facility components instead of infrastructure_score": (dict(num_plain=no_infra + FACILITY_COMPONENTS), None),
        "Uncentred (pooled) log funding": (dict(centre_funding=False), None),
        "Unlogged pupil-teacher ratio": (dict(num_plain=swap("log_pupil_teacher_ratio", "pupil_teacher_ratio")), None),
        "Unlogged pupils per classroom": (dict(num_plain=swap("log_pupils_per_classroom", "pupils_per_classroom")), None),
        "Textbook ratio capped at 1.2": ({}, _cap_tpr),
        "Unverified funding treated as missing (group-median imputed in-fold)": ({}, _unverified_missing),
        "County instead of region": (dict(nominal=[c for c in NOMINAL if c != "region"] + ["county"]), None),
        "Optional shares added (special needs, female, degree)": (dict(num_with_indicator=NUM_WITH_INDICATOR + ["special_needs_share", "degree_share"],
                                                                      num_plain=NUM_PLAIN + ["female_share"]), None),
        "Infrastructure: equal component weights": ({}, _equal_weight_infra),
        "Infrastructure: first principal component (fitted in-fold)": (dict(num_plain=no_infra, pca_columns=FACILITY_COMPONENTS, pca_name="infra_pc1"), None),
    }


def variant_model_frame(frame: pd.DataFrame, design: dict, mutate=None) -> pd.DataFrame:
    """Model frame of one variant: apply the row-wise mutation to a copy, then select the variant's raw inputs."""
    f2 = frame.copy()
    if mutate:
        mutate(f2)
    cols = model_input_columns(**{k: v for k, v in design.items() if k in DESIGN_KEYS})
    return to_model_frame(f2, cols, nominal=design.get("nominal", NOMINAL), year=design.get("year", YEAR))
