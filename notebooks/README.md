# Phase C — Data Science notebooks

> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**

These notebooks implement the research workflow in [DATA_SCIENCE_METHODOLOGY.md §8.0](../pre_development/07_data_science/DATA_SCIENCE_METHODOLOGY.md). They are added one at a time, each after the previous one has been reviewed.

| # | Notebook | Status |
|---|---|---|
| 01 | [`01_data_understanding.ipynb`](01_data_understanding.ipynb) | Complete; awaiting review |
| 02 | [`02_data_cleaning.ipynb`](02_data_cleaning.ipynb) | Complete; review decisions implemented (its Section 1.4 and 8.2) |
| 02b | [`02b_funding_unit_corrections.ipynb`](02b_funding_unit_corrections.ipynb) | Complete; reviewer approval of the five corrections pending (produces `cleaned_v2` from `cleaned_v1`) |
| 03 | `03_exploratory_analysis.ipynb` | Review findings addressed; awaiting review (Sections 2–16 read `cleaned_v1`; Section 17 compares `cleaned_v2`; writes no files) |
| 04 | [`04_feature_engineering.ipynb`](04_feature_engineering.ipynb) | Complete; awaiting review (reads `cleaned_v2` only; designs features, preprocessing and validation; trains no model). Its helpers now live in `src/feature_engineering.py`; outputs unchanged |
| 05 | [`05_linear_regression.ipynb`](05_linear_regression.ipynb) | Complete; awaiting review (baselines, OLS, Ridge, Lasso on scenario Q-A; OLS selected; uses `cleaned_v2`, whose correction approval is still **pending**). Its helpers now live in `src/modelling.py`; outputs unchanged |
| 06 | [`06_logistic_regression.ipynb`](06_logistic_regression.ipynb) | Complete; awaiting review (three baselines and regularised logistic regression on scenario Q-A; L2, C = 1, unweighted selected; threshold for recall >= 0.80 frozen on development folds; uses `cleaned_v2`, whose correction approval is still **pending**) |

## Environment

| Item | Value |
|---|---|
| Python used for execution | 3.15.2 (Windows 10) |
| Packages | Pinned in [`requirements.txt`](requirements.txt) |
| Random seed | 20251203 (the dataset generator's seed; used only for row sampling in figures) |

**Python version note.** The development-environment plan names Python 3.12 or newer. On the machine where notebook 01 was run, the Python 3.12 installation is damaged: its `python.exe` and `pythonw.exe` are 0-byte files, so Windows reports "not a valid Win32 application". Python 3.13 is not installed. The notebook was therefore executed with the working Python 3.15.2 installation. The damaged 3.12 installation can be repaired with the official installer's **Repair** option; nothing was changed on the system for this notebook.

**Project virtual environment.** From notebook 02 onwards the notebooks run in a project virtual environment, `.venv` at the repository root (not committed). It was created with Python 3.15.2 and populated from `requirements.txt`, which now includes `pyarrow` for Parquet output. No package was installed globally for it.

## Running a notebook

From the repository root, with the project virtual environment **activated** (`.venv\Scripts\activate` on Windows, `source .venv/bin/activate` elsewhere). Activation matters: the `jupyter` launcher finds its subcommands and the `python3` kernel on PATH, so without it a global installation may be used instead.

```bash
cd notebooks
jupyter lab                      # interactive
# or, non-interactively, re-execute from a clean kernel and save the outputs:
jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=900 01_data_understanding.ipynb
```

Notebook 01 takes about 3 minutes, notebook 02 about 2 minutes, notebook 02b about 30 seconds, notebook 03 about 3 minutes, notebook 04 about 1 minute, notebook 05 about 6 minutes (nested cross-validation) and notebook 06 about 6–9 minutes (nested cross-validation over 16 configurations). Notebooks 01 and 02 hold the raw and reference files in memory as text, about 330 MB each, plus several working copies, so a machine with at least 4 GB of free memory is advisable. It finds the `dataset/` folder by walking up from the notebook's folder, so it must be run inside the repository.

## Outputs

Notebook 02 writes to `work/` at the repository root. The cleaned dataset is written twice, as `cleaned_v1.parquet` (the file later notebooks read) and `cleaned_v1.csv`. The two are verified identical, both regenerate byte for byte, and both are left out of git (about 39 MB as CSV); their MD5s are printed in the notebook. The small committed logs are: `cleaning_log_v1.csv`, `category_mappings_v1.csv`, `duplicate_resolution_v1.csv`, `school_id_recovery_v1.csv`, `cleaning_exceptions_v1.csv`, `underperformance_cutoffs_v1.csv`, `label_changes_v1.csv`, `cleaning_scores_v1.csv` and `cleaning_column_agreement_v1.csv`.

Notebook 02b writes `cleaned_v2.parquet` and `cleaned_v2.csv` (also left out of git; MD5s `6ebc594c18b16f45ebaefe24598f95eb` and `2bc4956602165259732954e3b6b05996`). The v2 files are `cleaned_v1` with five cells corrected: two confirmed funding unit errors. The committed log `funding_corrections_v2.csv` records each change. `cleaned_v1` is never modified and remains the baseline (Parquet MD5 `275a9e5a0ffc65f87b5aaedd5df5a89a`, CSV MD5 `7f9a73021ecadf2a4b635309fab966c1`).

Notebook 04 reads `cleaned_v2.parquet` only and writes new files; it overwrites nothing:

| File | Label | In git | MD5 |
|---|---|---|---|
| `features_v1.parquet`, `features_v1.csv` | Exploratory derived data: all 100,000 rows with identifiers, targets, candidate columns and 9 row-wise features (logs, shares, the unverified-funding flag). No fitted parameters; **not model-ready** | No (regenerate; byte-identical on rerun) | `6b75a971baedfd1c39899d223be09b15`, `694b2a2d309af1c1d8c72ff554934dcb` |
| `feature_dictionary_v1.csv` | Metadata: feature dictionary | Yes | `5eab1d74a4491fa46b46f73424798666` |
| `feature_sets_v1.json` | Metadata: feature sets per task and scenario, and the unfitted preprocessing and validation design | Yes | `a3d45d9b473b8de3b77b9723f780212c` |
| `split_assignment_v1.csv` | Metadata: proposed school-level hold-out, CV folds and county folds (seed 42) | Yes | `dcaa44350c5fe58c352cd05814a0c76b` |

Imputation, scaling, encoding and the group-centring of funding are fitted inside each training fold in notebooks 05 and 06; no transformed matrix is exported.

Notebook 05 writes two small results files (committed): `regression_results_v1.json` (configuration, search spaces, seeds, package versions, input checksums, cross-validated, test, county-held-out and sensitivity metrics; MD5 `a00469a7b56b77226631ffb2c68b8e6e`) and `regression_coefficients_v1.csv` (OLS coefficients with cluster-robust 95% CIs; MD5 `ee48f1135c4c8a5b69bb992b90989c54`). Both regenerate byte for byte. No fitted model object is saved.

Notebook 06 writes two small results files (committed): `classification_results_v1.json` (target and positive class, search space, selection rule, selected configuration, frozen threshold, calibration check, seeds, package versions, input checksums, cross-validated, test, county-held-out and sensitivity metrics; MD5 `2517c59994f7e062f3710f39dd6af6bc`) and `classification_coefficients_v1.csv` (logistic coefficients and odds ratios with cluster-robust 95% CIs; MD5 `2a90ea2b8daa5f088574478a0a11b92b`). Both regenerate byte for byte. No fitted model object is saved.

## Shared code and tests

Feature construction, the unfitted preprocessing design and the documented sensitivity variants live in [`../src/feature_engineering.py`](../src/feature_engineering.py), imported by notebooks 04, 05 and 06. The modelling helpers live in [`../src/modelling.py`](../src/modelling.py), imported by notebooks 05 and 06: grouped folds and nested CV, the level × ownership baselines, the school-cluster bootstrap, classification metrics, the recall-threshold rule and calibration checks. They were moved from notebook 05 with unchanged arithmetic, and notebook 05 reproduces its outputs byte for byte. Each notebook adds `src/` to `sys.path`. The unit tests (`tests/test_feature_engineering.py`, `tests/test_modelling.py`) use only the standard library:

```bash
python -m unittest discover -s tests -v      # from the repository root, with the virtual environment active
```

## Rules followed

- The raw dataset is read, never written; each notebook verifies its checksum at the start and the end.
- The reference dataset and the injection log are used only for verification and scoring, never to choose cleaning rules.
- No imputation, cleaning or model training happens before the notebook whose purpose it is.
- Results describe synthetic data and must not be presented as Kenyan education statistics. No causal claims are made.
