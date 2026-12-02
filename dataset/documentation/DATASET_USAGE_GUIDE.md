# Dataset Usage Guide

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**

## 1. Which file should I use?

| File | Use it for | Do **not** use it for |
|---|---|---|
| `raw/school_performance_resource_allocation_raw.csv` | All analysis, cleaning practice, and testing of the future application | — |
| `reference/school_performance_resource_allocation_reference.csv` | *After* cleaning: measuring cleaning accuracy; verifying the generator; quick method prototyping where clean data is explicitly wanted | Filling in or "looking up" correct values during cleaning. The application must never read it during user cleaning operations. |
| `reference/data_quality_injection_log.csv` | Scoring how many injected issues your validation detected and your cleaning fixed | Driving the cleaning itself |
| `schema/dataset_schema.json` | Programmatic validation rules, allowed values, model-use flags | — |

## 2. Load the CSV into pandas

```python
import pandas as pd

RAW = "dataset/raw/school_performance_resource_allocation_raw.csv"

# Option A — inspect the data exactly as stored (recommended for validation work).
# Everything is read as text and only empty cells become NaN, so tokens like "N/A" stay visible.
raw_text = pd.read_csv(RAW, dtype=str, keep_default_na=False, na_values=[""])

# Option B — default parsing (convenient, but it silently turns "N/A", "n/a", "nil" into NaN
# and leaves mixed columns as object dtype).
raw = pd.read_csv(RAW)
```

## 3. Inspect the dataset

```python
raw.shape                      # (101000, 61)
raw.head()
raw.columns.tolist()
raw.sample(5, random_state=1)
```

## 4. Check dimensions and the panel structure

```python
raw["school_id"].nunique()                     # inflated by ID format variants
raw["academic_year"].value_counts().head(15)   # note non-standard values such as "FY2019"
```

## 5. Inspect data types

```python
raw.dtypes.value_counts()
raw.dtypes[raw.dtypes == "object"]             # numeric columns showing as object contain text
pd.to_numeric(raw["annual_school_budget"], errors="coerce").isna().sum()  # NaN + unparseable values
bad = raw_text["annual_school_budget"].dropna()
bad[pd.to_numeric(bad, errors="coerce").isna()].head()                    # e.g. "1,234,500", "KES 1234500"
```

## 6. Inspect missing values

```python
miss = raw_text.isna().mean().sort_values(ascending=False)
miss[miss > 0].round(4)
# Missingness by group (is it MAR?)
raw_text.groupby(raw_text["school_ownership"].str.strip().str.lower())["annual_school_budget"] \
        .apply(lambda s: s.isna().mean())
```

## 7. Identify duplicates

```python
raw.duplicated().sum()                                   # exact duplicates → 800
raw.duplicated(subset=["record_id"]).sum()               # → 1000
key = raw.dropna(subset=["school_id"]).duplicated(subset=["school_id", "academic_year"], keep=False)
raw.loc[raw["school_id"].notna()][key].sort_values(["school_id", "academic_year"]).head()
```

**Resolving conflicting duplicates.** Duplicates were inserted at random positions, so **do not assume the first occurrence is the original**: for 102 of the 200 conflicting records, the inserted copy comes first. Prefer the copy that is internally consistent:

```python
t = pd.to_numeric(raw["total_teachers"], errors="coerce")
consistent = t == pd.to_numeric(raw["trained_teachers"], errors="coerce") + pd.to_numeric(raw["untrained_teachers"], errors="coerce")
# within each duplicated key, keep the consistent copy (then the most complete one), and log the rule
```

This rule recovers the original `total_teachers` value in 194 of the 200 cases ([integrity report](../validation/dataset_integrity_report.md)).

## 8. Begin exploratory data analysis

```python
num = ["total_enrollment", "pupil_teacher_ratio", "textbook_to_pupil_ratio",
       "pupils_per_classroom", "infrastructure_score", "mean_exam_score"]
work = raw.copy()
for c in num:
    work[c] = pd.to_numeric(work[c], errors="coerce")
work[num].describe().T
work["mean_exam_score"].plot.hist(bins=40)
work.plot.scatter("pupil_teacher_ratio", "mean_exam_score", alpha=0.1)
work[num].corr(method="spearman").round(2)
```

Do EDA properly **after** cleaning. Before cleaning, use it to *discover* problems (impossible values, odd categories).

## 9. Preserve the original data

- Never write over `raw/*.csv`. Treat it as read-only (optionally make the file read-only in the operating system).
- Record its hash: `python -c "import hashlib;print(hashlib.sha256(open('dataset/raw/school_performance_resource_allocation_raw.csv','rb').read()).hexdigest())"`.
- Keep cleaning code in scripts or notebooks under version control so that the cleaned file can be regenerated.

## 10. Create working copies

```python
work = raw_text.copy(deep=True)     # all edits happen on `work`
# ... cleaning steps ...
work.to_parquet("work/cleaned_v1.parquet", index=False)   # versioned outputs outside dataset/raw
```

Keep a simple cleaning log (step, columns, rows affected) alongside each saved version.

## 11. Use the reference dataset appropriately

```python
ref = pd.read_csv("dataset/reference/school_performance_resource_allocation_reference.csv")
log = pd.read_csv("dataset/reference/data_quality_injection_log.csv", dtype=str, keep_default_na=False)

# Example: accuracy of your county standardisation, measured AFTER cleaning
injected = log.query("column == 'county' and issue_type in ['categorical_variant','spelling_variant']")
merged = (work.drop_duplicates("record_id").set_index("record_id")["county"]
          .reindex(injected["record_id"]).to_frame("cleaned")
          .join(ref.set_index("record_id")["county"].rename("truth")))
(merged["cleaned"] == merged["truth"]).mean()
```

## 12. Prepare the data for supervised learning

```python
TARGET_REG, TARGET_CLF = "mean_exam_score", "underperformance_status"
NEVER_FEATURES = {
    "record_id", "record_provenance", "school_id", "school_name",       # identifiers
    "mean_exam_score", "performance_category", "underperformance_status",  # targets and target bands
    "untrained_teachers", "classrooms_needing_repair", "total_textbooks",   # exact linear redundancy
}
labelled = clean[clean[TARGET_REG].notna()]                  # do NOT impute the target
features = ["pupil_teacher_ratio", "textbook_to_pupil_ratio", "pupils_per_classroom",
            "trained_teacher_ratio", "infrastructure_score", "teacher_availability",
            "teacher_experience_average", "funding_per_pupil", "total_enrollment",
            "school_ownership", "urban_rural", "education_level", "region"]
X, y, groups = labelled[features], labelled[TARGET_REG], labelled["school_id"]
```

Then build a scikit-learn `Pipeline` (imputation → scaling → one-hot) and evaluate with `GroupKFold(n_splits=5)` using `groups`. See [ML_DATA_PREPARATION_PLAN.md](../../pre_development/07_data_science/ML_DATA_PREPARATION_PLAN.md).

## 13. Avoid leakage — checklist

- [ ] No identifier, target, or target-derived column (`performance_category`) among the features.
- [ ] Split by `school_id` (GroupKFold) or by time, never by random rows, when evaluating.
- [ ] Imputers, scalers and encoders are fitted inside the pipeline on training folds only.
- [ ] `previous_year_mean_score` is used only for the "forecast next year for known schools" question, with a temporal split.
- [ ] The underperformance label definition is fixed before modelling and is not tuned against the test set.
- [ ] The decision threshold is chosen on validation folds, never on the test set.
- [ ] The composite scores (`infrastructure_score`, `resource_availability_score`) are not combined with all of their own components in one linear model.
