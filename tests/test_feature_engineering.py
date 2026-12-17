"""Unit tests for src/feature_engineering.py (standard-library unittest; no extra dependency).

Run from the repository root:  python -m unittest discover -s tests -v
"""
import sys
import unittest
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import feature_engineering as fe  # noqa: E402

WATER = {"Piped": 1.0, "Borehole": 1.0, "Rainwater harvesting": 0.6, "Water vendor": 0.3, "No source": 0.0}


def toy_frame(n=40, seed=0):
    """A small synthetic frame with every column the module reads."""
    r = np.random.default_rng(seed)
    enr = r.integers(100, 900, n)
    teachers = r.integers(5, 30, n)
    classrooms = r.integers(4, 20, n)
    fpp = r.uniform(3000, 90000, n).round(2)
    d = pd.DataFrame({
        "pupil_teacher_ratio": enr / teachers, "pupils_per_classroom": enr / classrooms,
        "funding_per_pupil": fpp, "total_enrollment": pd.array(enr, dtype="Int64"),
        "annual_school_budget": (fpp * enr).round(2),
        "students_with_special_needs": pd.array(r.integers(0, 20, n), dtype="Int64"),
        "female_enrollment": pd.array(enr // 2, dtype="Int64"),
        "teachers_with_degree": pd.array(r.integers(0, 5, n), dtype="Int64"),
        "total_teachers": pd.array(teachers, dtype="Int64"),
        "classrooms_in_good_condition": pd.array(classrooms // 2, dtype="Int64"),
        "total_classrooms": pd.array(classrooms, dtype="Int64"),
        "teacher_experience_average": r.uniform(1, 25, n), "teacher_availability": r.uniform(70, 100, n),
        "textbook_to_pupil_ratio": r.uniform(0.1, 1.2, n), "trained_teacher_ratio": r.uniform(0.5, 1, n),
        "infrastructure_score": r.uniform(20, 95, n),
        "school_ownership": r.choice(["Public", "Private"], n), "education_level": r.choice(["Primary", "Secondary"], n),
        "geographical_location": r.choice(["Rural", "Urban centre", "Peri-urban", "Remote rural"], n),
        "region": r.choice(["Coast", "Central", "Nyanza"], n),
        "academic_year": pd.array(r.integers(2015, 2025, n), dtype="Int64"),
        "sanitation_facilities": pd.array(r.integers(1, 30, n), dtype="Int64"),
        "water_access": r.choice(list(WATER), n),
    })
    for c in fe.FACILITY_YES_NO:
        d[c] = r.choice(["Yes", "No"], n)
    derived, _ = fe.derive_features(d)
    return pd.concat([d, derived], axis=1)


class TestRowWiseFeatures(unittest.TestCase):
    def test_zero_denominators_give_nan_and_are_counted(self):
        d = toy_frame(6)
        d.loc[0, "total_classrooms"] = 0
        d.loc[1, "pupil_teacher_ratio"] = 0.0
        out, counts = fe.derive_features(d)
        self.assertTrue(np.isnan(out.loc[0, "good_classroom_share"]))
        self.assertTrue(np.isnan(out.loc[1, "log_pupil_teacher_ratio"]))
        self.assertEqual(counts["good_classroom_share"], 1)
        self.assertEqual(counts["log_pupil_teacher_ratio"], 1)
        self.assertFalse(np.isinf(out.to_numpy(float)).any())

    def test_logs_and_shares(self):
        d = toy_frame(10)
        np.testing.assert_allclose(d["log_funding_per_pupil"], np.log(d["funding_per_pupil"]))
        np.testing.assert_allclose(d["female_share"], d["female_enrollment"].astype(float) / d["total_enrollment"].astype(float))

    def test_unverified_flag(self):
        d = toy_frame(5)
        d.loc[0, "annual_school_budget"] = np.nan                       # budget missing -> unverified
        d.loc[1, "funding_per_pupil"] = d.loc[1, "funding_per_pupil"] + 5  # disagrees with budget -> unverified
        out, _ = fe.derive_features(d)
        self.assertEqual(out["funding_per_pupil_unverified"].tolist()[:3], [1, 1, 0])

    def test_infrastructure_score_schema_weights(self):
        self.assertEqual(sum(fe.INFRA_WEIGHTS.values()), 100)
        d = toy_frame(8)
        comp = fe.infrastructure_components(d, WATER)
        self.assertEqual(list(comp.columns), fe.FACILITY_COMPONENTS)
        full = comp.assign(**{c: 1.0 for c in comp.columns})          # every component at its maximum
        np.testing.assert_allclose(fe.infrastructure_score_from_components(full), 100.0)


class TestLeakageGuard(unittest.TestCase):
    def test_targets_identifiers_and_derived_are_rejected(self):
        bad = fe.leakage_violations(["mean_exam_score", "underperformance_status", "performance_category",
                                     "school_id", "relative_score", "pupil_teacher_ratio"])
        self.assertEqual(set(bad), {"mean_exam_score", "underperformance_status", "performance_category",
                                    "school_id", "relative_score"})

    def test_lag_only_in_qb(self):
        self.assertEqual(fe.leakage_violations(["previous_year_mean_score"], "Q-A"), ["previous_year_mean_score"])
        self.assertEqual(fe.leakage_violations(["previous_year_mean_score"], "Q-B"), [])

    def test_core_is_clean(self):
        self.assertEqual(fe.leakage_violations(fe.CORE), [])


class TestPreprocessor(unittest.TestCase):
    def test_group_median_centering_uses_fit_rows_only(self):
        fit = pd.DataFrame({"v": [1.0, 3.0, 10.0, 20.0], "g1": ["a", "a", "b", "b"], "g2": ["x"] * 4})
        new = pd.DataFrame({"v": [5.0, np.nan, 7.0], "g1": ["a", "b", "c"], "g2": ["x", "x", "x"]})
        t = fe.GroupMedianCentering("v", ("g1", "g2")).fit(fit)
        out = t.transform(new).ravel()
        self.assertAlmostEqual(out[0], 5.0 - 2.0)             # group a median = 2
        self.assertAlmostEqual(out[1], 0.0)                   # missing -> its group median -> 0
        self.assertAlmostEqual(out[2], 7.0 - 6.5)             # unseen group c -> overall fit median 6.5

    def test_default_design_shape_and_no_nan(self):
        d = toy_frame(200)
        X = fe.to_model_frame(d)
        self.assertEqual(list(X.columns), fe.model_input_columns())
        pre = fe.build_preprocessor().fit(X)
        Z = pre.transform(X)
        self.assertFalse(np.isnan(Z).any())
        names = list(pre.get_feature_names_out())
        self.assertIn("funding__log_funding_per_pupil_centred", names)
        self.assertEqual(sum(n.startswith("missing__") for n in names), 2)

    def test_fitted_parameters_come_from_fit_rows(self):
        d = toy_frame(300)
        X = fe.to_model_frame(d)
        a, b = X.iloc[:150], X.iloc[150:]
        pre = fe.build_preprocessor().fit(a)
        imp = pre.named_transformers_["num"].named_steps["impute"]
        np.testing.assert_allclose(imp.statistics_, a[fe.NUM_WITH_INDICATOR + fe.NUM_PLAIN].median().to_numpy())

    def test_unseen_category_maps_to_reference_with_warning(self):
        d = toy_frame(200)
        X = fe.to_model_frame(d)
        pre = fe.build_preprocessor().fit(X)
        probe = X.head(1).copy()
        probe["region"] = "Unseen"
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always")
            names = list(pre.get_feature_names_out())
            z = pd.DataFrame(pre.transform(probe), columns=names)
        self.assertTrue((z.filter(like="nominal__region_") == 0).all(axis=None))
        self.assertTrue(any(issubclass(w.category, UserWarning) for w in caught))

    def test_alternative_designs_build(self):
        d = toy_frame(200).join(fe.infrastructure_components(toy_frame(200), WATER).drop(columns="good_classroom_share"))
        pre = fe.build_preprocessor(centre_funding=False, num_plain=["pupil_teacher_ratio"], year=[],
                                    pca_columns=fe.FACILITY_COMPONENTS)
        cols = fe.model_input_columns(num_plain=["pupil_teacher_ratio"], year=[], pca_columns=fe.FACILITY_COMPONENTS)
        Z = pre.fit_transform(fe.to_model_frame(d, cols, year=[]))
        self.assertFalse(np.isnan(Z).any())


if __name__ == "__main__":
    unittest.main()
