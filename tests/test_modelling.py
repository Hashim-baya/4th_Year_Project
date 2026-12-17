"""Unit tests for src/modelling.py and the sensitivity variants of src/feature_engineering.py (stdlib unittest).

Run from the repository root:  python -m unittest discover -s tests -v
"""
import sys
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import average_precision_score, f1_score, precision_score, recall_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import feature_engineering as fe  # noqa: E402
import modelling as ml  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
from test_feature_engineering import toy_frame  # noqa: E402


def toy_classification(n=600, seed=1):
    r = np.random.default_rng(seed)
    X = pd.DataFrame({"x1": r.normal(size=n), "x2": r.normal(size=n),
                      "education_level": r.choice(["Primary", "Secondary"], n),
                      "school_ownership": r.choice(["Public", "Private"], n)})
    p = 1 / (1 + np.exp(-(-1.1 + 1.5 * X["x1"] - 0.7 * X["x2"])))
    y = (r.uniform(size=n) < p).astype(int).to_numpy()
    school = np.repeat(np.arange(n // 4), 4)             # 4 rows per school
    fold = school % 5                                     # school-grouped fold labels
    return X, y, school, fold


class TestFoldsAndCV(unittest.TestCase):
    def test_folds_partition_rows_and_keep_groups_together(self):
        _, _, school, fold = toy_classification()
        folds = ml.folds_from_labels(fold)
        self.assertEqual(len(folds), 5)
        self.assertEqual(sorted(np.concatenate([va for _, va in folds])), list(range(len(fold))))
        for tr, va in folds:
            self.assertFalse(set(school[tr]) & set(school[va]))

    def test_inner_folds_exclude_the_outer_validation_fold(self):
        _, _, _, fold = toy_classification()
        tr, _ = ml.folds_from_labels(fold)[2]
        inner = ml.inner_folds(fold, tr)
        self.assertEqual(len(inner), 4)
        for itr, iva in inner:
            self.assertNotIn(2, set(fold[tr][iva]))
            self.assertLess(max(itr.max(), iva.max()), len(tr))

    def test_cross_validate_classifier_fills_every_oof_probability(self):
        X, y, _, fold = toy_classification()
        res, oof = ml.cross_validate_model(lambda: LogisticRegression(), X[["x1", "x2"]], y, ml.folds_from_labels(fold),
                                           metric_fn=ml.ranking_metrics, method="proba")
        self.assertFalse(np.isnan(oof).any())
        self.assertTrue(((oof > 0) & (oof < 1)).all())
        self.assertIn("val_PR_AUC", res.columns)
        self.assertGreater(res["val_ROC_AUC"].mean(), 0.7)

    def test_classifier_cv_threshold_comes_from_training_rows(self):
        X, y, _, fold = toy_classification()
        folds = ml.folds_from_labels(fold)
        res, oof = ml.cross_validate_classifier(lambda: LogisticRegression(), X[["x1", "x2"]], y, folds, 0.80)
        tr, va = folds[0]
        m = LogisticRegression().fit(X[["x1", "x2"]].iloc[tr], y[tr])
        t = ml.policy_threshold(y[tr], m.predict_proba(X[["x1", "x2"]].iloc[tr])[:, 1], 0.80)
        self.assertAlmostEqual(res.loc[0, "threshold"], t)
        self.assertAlmostEqual(res.loc[0, "val_recall"],
                               recall_score(y[va], m.predict_proba(X[["x1", "x2"]].iloc[va])[:, 1] >= t))
        self.assertFalse(np.isnan(oof).any())

    def test_nested_cv_records_the_chosen_parameter_per_outer_fold(self):
        X, _, _, fold = toy_classification()
        yr = X["x1"].to_numpy() * 2 + np.random.default_rng(0).normal(size=len(X))
        res, oof = ml.nested_cv(lambda: Ridge(), {"alpha": [0.1, 10.0]}, X[["x1", "x2"]], yr, fold,
                                scoring="neg_mean_absolute_error", chosen={"alpha chosen": "alpha"})
        self.assertEqual(len(res), 5)
        self.assertTrue(set(res["alpha chosen"]) <= {0.1, 10.0})
        self.assertFalse(np.isnan(oof).any())

    def test_summaries(self):
        res = pd.DataFrame({"val_MAE": [1.0, 2.0, 3.0], "train_MAE": [1.0, 1.0, 1.0],
                            "val_RMSE": [1, 1, 1], "val_R2": [0.5, 0.5, 0.5]})
        s = ml.summarise_regression(res, "m")
        self.assertAlmostEqual(s["CV MAE"], 2.0)
        self.assertAlmostEqual(s["CV/train MAE gap (%)"], 100.0)
        lo, hi = ml.t_interval(res["val_MAE"])
        self.assertAlmostEqual((lo + hi) / 2, 2.0)
        d = ml.paired_difference(res, res.assign(val_MAE=res["val_MAE"] - 1), "MAE")
        self.assertAlmostEqual(d["mean"], 1.0)
        self.assertEqual(d["folds_a_higher"], 3)


class TestClassificationMetrics(unittest.TestCase):
    def test_metrics_match_sklearn(self):
        X, y, _, _ = toy_classification()
        prob = LogisticRegression().fit(X[["x1", "x2"]], y).predict_proba(X[["x1", "x2"]])[:, 1]
        m = ml.classification_metrics(y, prob, 0.3)
        flag = prob >= 0.3
        self.assertAlmostEqual(m["precision"], precision_score(y, flag))
        self.assertAlmostEqual(m["recall"], recall_score(y, flag))
        self.assertAlmostEqual(m["F1"], f1_score(y, flag))
        self.assertAlmostEqual(m["specificity"], recall_score(1 - y, ~flag))
        self.assertAlmostEqual(m["ROC_AUC"], roc_auc_score(y, prob))
        self.assertAlmostEqual(m["PR_AUC"], average_precision_score(y, prob))
        self.assertEqual(m["TP"] + m["FP"] + m["FN"] + m["TN"], len(y))

    def test_undefined_precision_is_nan(self):
        r = ml.rates_from_counts(0, 0, 5, 5)
        self.assertTrue(np.isnan(r["precision"]))
        self.assertEqual(r["recall"], 0.0)

    def test_policy_threshold_is_the_highest_reaching_the_recall_target(self):
        X, y, _, _ = toy_classification()
        prob = LogisticRegression().fit(X[["x1", "x2"]], y).predict_proba(X[["x1", "x2"]])[:, 1]
        t = ml.policy_threshold(y, prob, 0.80)
        self.assertGreaterEqual(recall_score(y, prob >= t), 0.80)
        above = prob[prob > t].min()                     # the next distinct, higher threshold
        self.assertLess(recall_score(y, prob >= above), 0.80)

    def test_policy_threshold_exact_cases(self):
        y = np.array([1, 1, 1, 1, 1, 0, 0])
        p = np.array([0.9, 0.8, 0.7, 0.6, 0.1, 0.5, 0.2])
        self.assertEqual(ml.policy_threshold(y, p, 0.80), 0.6)    # 4 of 5 positives
        self.assertEqual(ml.policy_threshold(y, p, 1.0), 0.1)
        with self.assertRaises(ValueError):
            ml.policy_threshold(np.zeros(3), np.ones(3) * 0.5)

    def test_calibration_of_well_calibrated_probabilities(self):
        r = np.random.default_rng(3)
        p = r.uniform(0.02, 0.98, 20000)
        y = (r.uniform(size=p.size) < p).astype(int)
        c = ml.calibration_slope_intercept(y, p)
        self.assertAlmostEqual(c["calibration_slope"], 1.0, delta=0.08)
        self.assertAlmostEqual(c["calibration_intercept"], 0.0, delta=0.05)
        t = ml.reliability_table(y, p, 10)
        self.assertEqual(len(t), 10)
        self.assertLess(t["gap"].abs().max(), 0.05)


class TestBaselines(unittest.TestCase):
    def test_group_prevalence_uses_training_rows_and_overall_fallback(self):
        X = pd.DataFrame({"education_level": ["Primary"] * 4 + ["Secondary"] * 2,
                          "school_ownership": ["Public"] * 6})
        y = np.array([1, 0, 0, 0, 1, 1])
        clf = ml.GroupPrevalenceClassifier().fit(X, y)
        new = pd.DataFrame({"education_level": ["Primary", "Secondary", "Primary"],
                            "school_ownership": ["Public", "Public", "Private"]})
        np.testing.assert_allclose(clf.predict_proba(new)[:, 1], [0.25, 1.0, 0.5])
        np.testing.assert_array_equal(clf.predict(new), [0, 1, 1])

    def test_group_mean_regressor(self):
        X = pd.DataFrame({"education_level": ["Primary", "Primary", "Secondary"], "school_ownership": ["Public"] * 3})
        reg = ml.GroupMeanRegressor().fit(X, np.array([10.0, 20.0, 50.0]))
        new = pd.DataFrame({"education_level": ["Primary", "Secondary"], "school_ownership": ["Public", "Private"]})
        np.testing.assert_allclose(reg.predict(new), [15.0, 80 / 3])

    def test_prevalence_baseline_matches_dummy_prior_with_one_group(self):
        X = pd.DataFrame({"education_level": ["Primary"] * 5, "school_ownership": ["Public"] * 5})
        y = np.array([1, 0, 0, 1, 0])
        a = ml.GroupPrevalenceClassifier().fit(X, y).predict_proba(X)
        b = DummyClassifier(strategy="prior").fit(X, y).predict_proba(X)
        np.testing.assert_allclose(a, b)


class TestSchoolBootstrap(unittest.TestCase):
    def setUp(self):
        r = np.random.default_rng(5)
        self.school = np.repeat([f"S{i}" for i in r.permutation(60)], 3)
        self.y = r.normal(50, 10, self.school.size)
        self.p = self.y + r.normal(0, 4, self.school.size)

    def test_regression_replicates_notebook_05_arithmetic(self):
        bs = ml.SchoolBootstrap(self.school, n_boot=50, seed=20251203)
        got = bs.regression(self.y, self.p)
        codes, uniq = pd.factorize(pd.Series(self.school))     # notebook 05 (commit 771b044), inline
        S = len(uniq)
        e = self.y - self.p
        idx = np.random.default_rng(20251203).integers(0, S, (50, S))
        n = np.bincount(codes, minlength=S)[idx].sum(1)
        mae = np.bincount(codes, np.abs(e), S)[idx].sum(1) / n
        np.testing.assert_array_equal(got["MAE"], mae)

    def test_identity_replicate_reproduces_point_estimates(self):
        bs = ml.SchoolBootstrap(self.school, n_boot=1)
        bs.idx = np.arange(bs.S)[None, :]                      # every school once = the original sample
        yb = (self.y > 55).astype(int)
        prob = 1 / (1 + np.exp(-(self.p - 55) / 3))
        point = ml.classification_metrics(yb, prob, 0.4)
        thr = bs.threshold_metrics(yb, prob >= 0.4)
        rank = bs.ranking_metrics(yb, prob)
        for k in ["precision", "recall", "specificity", "F1", "balanced_accuracy"]:
            self.assertAlmostEqual(thr[k][0], point[k])
        for k in ["ROC_AUC", "PR_AUC", "Brier"]:
            self.assertAlmostEqual(rank[k][0], point[k])
        self.assertAlmostEqual(bs.regression(self.y, self.p)["MAE"][0], np.abs(self.y - self.p).mean())

    def test_percentile_ci(self):
        self.assertEqual(ml.percentile_ci(np.arange(101), fmt=".1f"), "2.5 to 97.5")


class TestSensitivityVariants(unittest.TestCase):
    def test_variant_frames_do_not_modify_the_input_and_change_one_aspect(self):
        d = toy_frame(30)
        before = d.copy()
        variants = fe.sensitivity_variants()
        self.assertEqual(len(variants), 11)
        design, mutate = variants["Textbook ratio capped at 1.2"]
        Xv = fe.variant_model_frame(d.assign(textbook_to_pupil_ratio=d["textbook_to_pupil_ratio"] + 0.5), design, mutate)
        self.assertLessEqual(Xv["textbook_to_pupil_ratio"].max(), 1.2)
        pd.testing.assert_frame_equal(d, before)
        design, mutate = variants["Unverified funding treated as missing (group-median imputed in-fold)"]
        d.loc[:2, "funding_per_pupil_unverified"] = 1
        Xv = fe.variant_model_frame(d, design, mutate)
        self.assertEqual(int(Xv["log_funding_per_pupil"].isna().sum()), 3)
        self.assertFalse(d["log_funding_per_pupil"].isna().any())
        self.assertEqual(list(Xv.columns), list(fe.to_model_frame(d).columns))

    def test_every_variant_passes_the_leakage_guard(self):
        for name, (design, _) in fe.sensitivity_variants().items():
            cols = fe.model_input_columns(**{k: v for k, v in design.items() if k in fe.DESIGN_KEYS})
            self.assertEqual(fe.leakage_violations(cols), [], name)


if __name__ == "__main__":
    unittest.main()
