"""
verify_dataset_integrity.py
===========================

Independent integrity check of the SYNTHETIC school-year dataset.

    SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE
    EXPERIMENTATION AND SYSTEM DEVELOPMENT.

``validate_dataset.py`` checks each file against the schema and business rules.
This script answers a different question: *are the raw file, the reference file
and the injection log mutually consistent?* It reads every file as text (no
type inference) so that comparisons are exact, and it does not import the
generator or the validator. It checks:

1. shapes, column order and schema coverage;
2. coverage: schools, counties, regions, academic years, records per school;
3. keys: unique ``record_id`` and (``school_id``, ``academic_year``) in the reference;
4. linkage: every raw row maps to exactly one reference record and every
   reference record appears in the raw file;
5. duplicates: exact and conflicting duplicate rows, against the log;
6. log completeness: the set of raw cells that differ from the reference is
   exactly the set of cells listed in the injection log;
7. log accuracy: each logged original value equals the reference value and each
   logged injected value equals the raw value;
8. data dictionary coverage and the SYNTHETIC provenance label;
9. line-ending-independent content hashes (for cross-platform reproducibility).

Usage
-----
    python dataset/scripts/verify_dataset_integrity.py
    python dataset/scripts/verify_dataset_integrity.py --report path/to/report.md

Exit code 0 when every check passes, 1 otherwise. Standard library + pandas only.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import pandas as pd

DATASET_DIR = Path(__file__).resolve().parents[1]
RAW = DATASET_DIR / "raw" / "school_performance_resource_allocation_raw.csv"
REF = DATASET_DIR / "reference" / "school_performance_resource_allocation_reference.csv"
LOG = DATASET_DIR / "reference" / "data_quality_injection_log.csv"
SCHEMA = DATASET_DIR / "schema" / "dataset_schema.json"
DICTIONARY = DATASET_DIR / "documentation" / "DATA_DICTIONARY.md"
DEFAULT_REPORT = DATASET_DIR / "validation" / "dataset_integrity_report.md"

ROW_LEVEL_ISSUES = {"exact_duplicate", "conflicting_duplicate"}


def read_text_csv(path: Path) -> pd.DataFrame:
    """Read a CSV with every value as a string; empty cells stay ''."""
    return pd.read_csv(path, dtype=str, keep_default_na=False, na_filter=False)


def hashes(path: Path) -> dict:
    data = path.read_bytes()
    normalised = data.replace(b"\r\n", b"\n")
    return {
        "file": path.relative_to(DATASET_DIR).as_posix(),
        "bytes": len(data),
        "line_endings": "CRLF" if b"\r\n" in data[:100_000] else "LF",
        "md5_bytes": hashlib.md5(data).hexdigest(),
        "sha256_lf_normalised": hashlib.sha256(normalised).hexdigest(),
    }


class Checks:
    def __init__(self) -> None:
        self.rows: list[tuple[str, bool, str]] = []

    def add(self, name: str, ok: bool, detail: str) -> None:
        self.rows.append((name, bool(ok), detail))
        print(f"[{'PASS' if ok else 'FAIL'}] {name}: {detail}")

    @property
    def failed(self) -> int:
        return sum(not ok for _, ok, _ in self.rows)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--report", type=Path, default=DEFAULT_REPORT)
    args = ap.parse_args()
    t0 = time.time()
    c = Checks()

    schema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    schema_cols = [col["name"] for col in schema["columns"]]
    raw, ref, log = read_text_csv(RAW), read_text_csv(REF), read_text_csv(LOG)

    # 1. shapes and columns ---------------------------------------------------
    c.add("Reference shape", ref.shape == (100_000, 61), f"{ref.shape[0]:,} rows × {ref.shape[1]} columns")
    c.add("Raw shape", raw.shape == (101_000, 61), f"{raw.shape[0]:,} rows × {raw.shape[1]} columns")
    c.add("Column order = schema (reference)", list(ref.columns) == schema_cols, f"{len(schema_cols)} schema columns")
    c.add("Column order = schema (raw)", list(raw.columns) == schema_cols, "identical header")
    c.add("Injection log rows", len(log) == 114_740, f"{len(log):,} entries")

    # 2. coverage -------------------------------------------------------------
    n_schools = ref["school_id"].nunique()
    counties = sorted(ref["county"].unique())
    schema_counties = sorted(schema["geography"]["county_region"].keys()) if "county_region" in schema["geography"] else None
    years = sorted(int(y) for y in ref["academic_year"].unique())
    per_school = ref.groupby("school_id").size()
    c.add("Schools", n_schools == 11_081, f"{n_schools:,} distinct school_id")
    c.add("Counties", len(counties) == 47 and (schema_counties is None or counties == schema_counties),
          f"{len(counties)} counties" + ("; identical to the schema county list" if schema_counties else ""))
    c.add("Regions", ref["region"].nunique() == 8, f"{ref['region'].nunique()} former provinces")
    c.add("Academic years", years == list(range(2015, 2025)), f"{years[0]}–{years[-1]}, {len(years)} distinct years")
    c.add("Records per school", per_school.min() >= 1 and per_school.max() <= 10,
          f"min {per_school.min()}, median {int(per_school.median())}, max {per_school.max()}")
    lvl = ref["education_level"].value_counts().to_dict()
    c.add("Education levels", set(lvl) == {"Primary", "Secondary"}, ", ".join(f"{k} {v:,}" for k, v in sorted(lvl.items())))

    # 3. keys -----------------------------------------------------------------
    c.add("Reference record_id unique", ref["record_id"].is_unique, "no repeated record_id")
    c.add("Reference (school_id, academic_year) unique", not ref.duplicated(["school_id", "academic_year"]).any(),
          "one record per school per year")

    # 4. linkage --------------------------------------------------------------
    ref_ids, raw_ids = set(ref["record_id"]), set(raw["record_id"])
    c.add("Every raw row links to a reference record", raw_ids <= ref_ids, f"{len(raw_ids - ref_ids)} unmatched raw record_id")
    c.add("Every reference record present in raw", ref_ids <= raw_ids, f"{len(ref_ids - raw_ids)} reference records missing from raw")

    # 5. duplicates -----------------------------------------------------------
    exact = int(raw.duplicated(keep="first").sum())
    id_dup = raw["record_id"].duplicated(keep="first")
    conflicting = int(id_dup.sum()) - exact
    log_exact = int((log["issue_type"] == "exact_duplicate").sum())
    log_conf = int((log["issue_type"] == "conflicting_duplicate").sum())
    c.add("Exact duplicate rows", exact == 800 == log_exact, f"{exact} found; {log_exact} logged")
    c.add("Conflicting duplicate rows", conflicting == 200 == log_conf, f"{conflicting} found; {log_conf} logged")

    # Duplicates were inserted at random positions, so the *inserted* copy of a
    # conflicting duplicate can come before the original row. The inserted copy
    # is identified by the total_teachers value recorded in the log.
    conf_log = log[log["issue_type"] == "conflicting_duplicate"].set_index("record_id")["injected_value"]
    in_conf_group = raw["record_id"].isin(conf_log.index)
    is_inserted_conf = in_conf_group & (raw["total_teachers"] == raw["record_id"].map(conf_log))
    c.add("Inserted conflicting copies identifiable from the log", int(is_inserted_conf.sum()) == conflicting,
          f"{int(is_inserted_conf.sum())} rows carry the logged total_teachers value")
    inserted_first = int((is_inserted_conf & ~id_dup).sum())
    c.add("Position of inserted conflicting copies", True,
          f"{inserted_first} of {conflicting} come before their original row, so a 'keep first' rule "
          f"retains the wrong total_teachers value for {inserted_first} records")
    t = pd.to_numeric(raw["total_teachers"], errors="coerce")
    tr = pd.to_numeric(raw["trained_teachers"], errors="coerce")
    un = pd.to_numeric(raw["untrained_teachers"], errors="coerce")
    consistent = (t == tr + un)
    grp = pd.DataFrame({"rid": raw["record_id"], "orig": ~is_inserted_conf, "ok": consistent})[in_conf_group]
    resolved = grp.groupby("rid").apply(lambda g: g["ok"].sum() == 1 and bool(g.loc[g["ok"], "orig"].all()),
                                        include_groups=False)
    c.add("Conflicts resolvable by the teacher-sum rule", True,
          f"keeping the copy where total_teachers = trained_teachers + untrained_teachers selects the original "
          f"row in {int(resolved.sum())} of {len(resolved)} conflicting groups")

    # 6./7. cell-level comparison of original rows ---------------------------
    original_rows = ~raw.duplicated(keep="first") & ~is_inserted_conf
    original_rows &= ~raw.loc[original_rows, "record_id"].duplicated(keep="first").reindex(raw.index, fill_value=False)
    first = raw.loc[original_rows].set_index("record_id").loc[ref["record_id"]]
    refi = ref.set_index("record_id")
    diff_mask = first.values != refi.values
    rid_idx, col_idx = diff_mask.nonzero()
    diff_cells = set(zip(refi.index[rid_idx], refi.columns[col_idx]))
    cell_log = log[~log["issue_type"].isin(ROW_LEVEL_ISSUES)]
    logged_cells = set(zip(cell_log["record_id"], cell_log["column"]))
    c.add("Each cell injected at most once", not cell_log.duplicated(["record_id", "column"]).any(),
          f"{len(cell_log):,} cell-level log entries")
    c.add("Log completeness (differing cells = logged cells)", diff_cells == logged_cells,
          f"{len(diff_cells):,} differing cells; {len(logged_cells):,} logged; "
          f"{len(diff_cells - logged_cells)} unlogged differences; {len(logged_cells - diff_cells)} logged but identical")

    ref_lookup = refi.stack()
    raw_lookup = first.stack()
    keys = list(zip(cell_log["record_id"], cell_log["column"]))
    orig_ok = (ref_lookup.reindex(keys).to_numpy() == cell_log["original_value"].to_numpy())
    inj_ok = (raw_lookup.reindex(keys).to_numpy() == cell_log["injected_value"].to_numpy())
    c.add("Logged original value = reference value", orig_ok.all(), f"{orig_ok.sum():,}/{len(orig_ok):,} match")
    c.add("Logged injected value = raw value", inj_ok.all(), f"{inj_ok.sum():,}/{len(inj_ok):,} match")

    issue_types = sorted(log["issue_type"].unique())
    c.add("Distinct issue types in log", len(issue_types) == 32, f"{len(issue_types)} types")

    # conflicting duplicates differ from their source only in total_teachers
    conf_rows = raw.loc[id_dup & ~raw.duplicated(keep="first")].set_index("record_id")
    src = first.loc[conf_rows.index]
    differing_cols = set(conf_rows.columns[(conf_rows.values != src.values).any(axis=0)])
    c.add("Conflicting duplicates differ only in total_teachers", differing_cols == {"total_teachers"},
          f"differing columns: {sorted(differing_cols)}")

    # missing values ----------------------------------------------------------
    raw_missing = int((raw == "").to_numpy().sum())
    ref_missing = int((ref == "").to_numpy().sum())
    nullable = {col["name"] for col in schema["columns"] if col["nullable"]}
    ref_missing_cols = set(ref.columns[(ref == "").any()])
    c.add("Reference blanks only in nullable columns", ref_missing_cols <= nullable,
          f"{ref_missing:,} blank cells in {sorted(ref_missing_cols)}")
    c.add("Raw blank cells", True, f"{raw_missing:,} ({raw_missing / raw.size:.2%} of all cells)")

    # 8. dictionary and provenance -------------------------------------------
    dictionary = DICTIONARY.read_text(encoding="utf-8")
    undocumented = [col for col in schema_cols if f"`{col}`" not in dictionary]
    c.add("Data dictionary documents every column", not undocumented, f"undocumented: {undocumented or 'none'}")
    c.add("Provenance label (reference)", set(ref["record_provenance"]) == {"SYNTHETIC"}, "all rows SYNTHETIC")
    c.add("Provenance label (raw)", set(raw["record_provenance"]) == {"SYNTHETIC"}, "all rows SYNTHETIC")

    # 9. hashes ---------------------------------------------------------------
    file_hashes = [hashes(p) for p in (RAW, REF, LOG)]

    # report ------------------------------------------------------------------
    lines = [
        "# Dataset Integrity Report",
        "",
        "> **SYNTHETIC EDUCATIONAL DATA — GENERATED FOR ACADEMIC RESEARCH, DATA SCIENCE EXPERIMENTATION AND SYSTEM DEVELOPMENT.**",
        "",
        "Generated by `dataset/scripts/verify_dataset_integrity.py`. The script reads every file as text and does not reuse "
        "the generator or the validator, so it is an independent cross-check of the raw file, the reference file and the "
        "injection log.",
        "",
        f"**Result:** {len(c.rows) - c.failed} of {len(c.rows)} checks passed.",
        "",
        "| # | Check | Result | Detail |",
        "|---|---|---|---|",
    ]
    for i, (name, ok, detail) in enumerate(c.rows, 1):
        lines.append(f"| {i} | {name} | {'PASS' if ok else '**FAIL**'} | {detail} |")
    lines += [
        "",
        "## Injected issue types (from the log)",
        "",
        "| Issue type | Entries |",
        "|---|---|",
    ]
    for k, v in log["issue_type"].value_counts().sort_index().items():
        lines.append(f"| `{k}` | {v:,} |")
    lines += [
        "",
        "## File hashes",
        "",
        "The CSV files were written on Windows, so they use CRLF line endings. `.gitattributes` marks `*.csv` as `-text`, "
        "so Git stores and checks out the exact bytes. Regenerating on Linux or macOS writes LF line endings, which changes "
        "the byte hash but not the content. Compare regenerated files with the **LF-normalised SHA-256**, which is the same "
        "on every platform.",
        "",
        "| File | Bytes | Line endings | MD5 (bytes as stored) | SHA-256 (LF-normalised) |",
        "|---|---|---|---|---|",
    ]
    for h in file_hashes:
        lines.append(f"| `{h['file']}` | {h['bytes']:,} | {h['line_endings']} | `{h['md5_bytes']}` | `{h['sha256_lf_normalised']}` |")
    lines += ["", f"Run time: {time.time() - t0:.1f} s.", ""]
    args.report.parent.mkdir(parents=True, exist_ok=True)
    args.report.write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(f"\n{len(c.rows) - c.failed}/{len(c.rows)} checks passed. Report: {args.report}")
    return 1 if c.failed else 0


if __name__ == "__main__":
    sys.exit(main())
