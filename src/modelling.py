"""Shared modelling utilities for the SPRAAS data-science notebooks (05 linear regression, 06 logistic regression).

The regression helpers were moved from notebook 05 (``05_linear_regression.ipynb``, commit 771b044) with their
arithmetic unchanged, including the order of the bootstrap random draws, so that notebook 05 reproduces its results.
The classification helpers were added for notebook 06.

* Validation: school-grouped folds are given as fold labels (``cv_fold`` / ``county_fold`` of
  ``work/split_assignment_v1.csv``); every model is fitted afresh on each training fold.
* Baselines: ``GroupMeanRegressor`` and ``GroupPrevalenceClassifier`` (level x ownership, learned from training rows).
* Uncertainty: ``SchoolBootstrap`` resamples whole schools (cluster bootstrap).

All data are synthetic. Nothing here reads or writes files.
"""
from __future__ import annotations

import math
import warnings

import numpy as np
import pandas as pd
from scipy import stats
from sklearn.base import BaseEstimator, ClassifierMixin, RegressorMixin
from sklearn.metrics import (average_precision_score, brier_score_loss, log_loss, mean_absolute_error, r2_score,
                             roc_auc_score, root_mean_squared_error)
from sklearn.model_selection import GridSearchCV


# --------------------------------------------------------------------------------------------------------------
# Folds
# --------------------------------------------------------------------------------------------------------------
def folds_from_labels(labels) -> list:
    """[(train positions, validation positions)] for each fold label, in sorted label order."""
    labels = np.asarray(labels)
    return [(np.flatnonzero(labels != k), np.flatnonzero(labels == k)) for k in np.unique(labels)]


def inner_folds(fold_labels, outer_train_idx) -> list:
    """Inner CV of an outer training part: leave one of its remaining folds out at a time, so the inner folds are
    grouped the same way as the outer ones. Positions are relative to the outer training part."""
    return folds_from_labels(np.asarray(fold_labels)[outer_train_idx])


# --------------------------------------------------------------------------------------------------------------
# Metrics
# --------------------------------------------------------------------------------------------------------------
def regression_metrics(y, p) -> dict:
    return {"MAE": mean_absolute_error(y, p), "RMSE": root_mean_squared_error(y, p), "R2": r2_score(y, p)}


def ranking_metrics(y, prob) -> dict:
    """Threshold-free metrics of predicted probabilities (positive class = 1)."""
    prob = np.clip(np.asarray(prob, float), 1e-15, 1 - 1e-15)
    return {"ROC_AUC": roc_auc_score(y, prob), "PR_AUC": average_precision_score(y, prob),
            "Brier": brier_score_loss(y, prob), "log_loss": log_loss(y, prob, labels=[0, 1])}


def confusion_counts(y, flag) -> dict:
    y, flag = np.asarray(y).astype(bool), np.asarray(flag).astype(bool)
    return {"TP": int((y & flag).sum()), "FP": int((~y & flag).sum()),
            "FN": int((y & ~flag).sum()), "TN": int((~y & ~flag).sum())}


def rates_from_counts(tp, fp, fn, tn) -> dict:
    """Threshold metrics from confusion counts (scalars or arrays); undefined ratios are NaN."""
    tp, fp, fn, tn = (np.asarray(v, float) for v in (tp, fp, fn, tn))
    with np.errstate(divide="ignore", invalid="ignore"):
        precision = np.where(tp + fp > 0, tp / (tp + fp), np.nan)
        recall = np.where(tp + fn > 0, tp / (tp + fn), np.nan)
        specificity = np.where(tn + fp > 0, tn / (tn + fp), np.nan)
        f1 = np.where(2 * tp + fp + fn > 0, 2 * tp / (2 * tp + fp + fn), np.nan)
    n = tp + fp + fn + tn
    out = {"accuracy": (tp + tn) / n, "precision": precision, "recall": recall, "specificity": specificity,
           "F1": f1, "balanced_accuracy": (recall + specificity) / 2, "flagged_share": (tp + fp) / n}
    return {k: (float(v) if np.ndim(v) == 0 else v) for k, v in out.items()}


def classification_metrics(y, prob, threshold) -> dict:
    """Confusion counts and threshold metrics at `threshold` (flag = prob >= threshold), plus the threshold-free
    ranking and probability metrics."""
    c = confusion_counts(y, np.asarray(prob) >= threshold)
    return {**c, **rates_from_counts(c["TP"], c["FP"], c["FN"], c["TN"]), **ranking_metrics(y, prob)}


def policy_threshold(y, prob, min_recall=0.80) -> float:
    """HIGHEST threshold t whose recall (flag = prob >= t) is at least `min_recall`: the threshold is lowered only
    as far as needed to reach the recall target. (Read literally, "the lowest threshold with recall >= 0.80" is
    t = 0, which flags every school.) Ties at t are flagged, so the recall can exceed the target."""
    y, prob = np.asarray(y).astype(bool), np.asarray(prob, float)
    pos = np.sort(prob[y])[::-1]
    if len(pos) == 0:
        raise ValueError("no positive cases: the recall target is undefined")
    k = max(1, math.ceil(round(min_recall * len(pos), 9)))
    return float(pos[k - 1])


def threshold_curve(y, prob, thresholds) -> pd.DataFrame:
    """Threshold metrics over a grid of thresholds."""
    prob = np.asarray(prob, float)
    rows = []
    for t in thresholds:
        c = confusion_counts(y, prob >= t)
        rows.append({"threshold": float(t), **rates_from_counts(c["TP"], c["FP"], c["FN"], c["TN"])})
    return pd.DataFrame(rows)


# --------------------------------------------------------------------------------------------------------------
# Calibration
# --------------------------------------------------------------------------------------------------------------
def reliability_table(y, prob, n_bins=10) -> pd.DataFrame:
    """Mean predicted probability vs observed share in equal-count bins of the prediction."""
    d = pd.DataFrame({"y": np.asarray(y, float), "p": np.asarray(prob, float)})
    d["bin"] = pd.qcut(d["p"].rank(method="first"), n_bins, labels=False)
    t = d.groupby("bin").agg(rows=("y", "size"), mean_predicted=("p", "mean"), observed_share=("y", "mean"),
                             p_min=("p", "min"), p_max=("p", "max"))
    t["gap"] = t["observed_share"] - t["mean_predicted"]
    return t


def calibration_slope_intercept(y, prob) -> dict:
    """Logistic recalibration: slope = coefficient of logit(p) in logit P(y=1) = a + b logit(p) (1 = ideal; < 1 means
    over-confident); calibration-in-the-large = intercept with the slope fixed at 1 (0 = ideal). Unpenalised fits."""
    import statsmodels.api as sm
    y = np.asarray(y, float)
    lp = np.log(np.clip(prob, 1e-12, 1 - 1e-12) / (1 - np.clip(prob, 1e-12, 1 - 1e-12)))
    fit = sm.GLM(y, sm.add_constant(lp), family=sm.families.Binomial()).fit()
    citl = sm.GLM(y, np.ones((len(y), 1)), family=sm.families.Binomial(), offset=lp).fit()
    return {"calibration_slope": float(fit.params[1]), "calibration_intercept": float(citl.params[0]),
            "mean_predicted": float(np.mean(prob)), "observed_share": float(np.mean(y))}


# --------------------------------------------------------------------------------------------------------------
# Cross-validation
# --------------------------------------------------------------------------------------------------------------
def predict_output(model, X, method="predict"):
    """`predict` for regressors; `proba` = probability of class 1 for classifiers."""
    return model.predict_proba(X)[:, 1] if method == "proba" else model.predict(X)


def cross_validate_model(make_model, X, y, folds, record_warnings=False, metric_fn=regression_metrics, method="predict"):
    """Fit a fresh model (make_model()) on each training fold and score it on the validation fold.
    Returns per-fold metrics (validation and training), out-of-fold predictions and, with record_warnings=True,
    the (fold, message) of every warning raised while fitting or predicting the validation fold."""
    rows, oof, caught_all = [], np.full(len(y), np.nan), []
    for k, (tr_i, va_i) in enumerate(folds):
        model = make_model()
        with warnings.catch_warnings(record=True) as caught:
            if record_warnings:
                warnings.simplefilter("always")
            model.fit(X.iloc[tr_i], y[tr_i])
            p_va = predict_output(model, X.iloc[va_i], method)
        caught_all += [(k, str(w.message)) for w in caught]
        p_tr = predict_output(model, X.iloc[tr_i], method)
        oof[va_i] = p_va
        rows.append({"fold": k, **{f"val_{m}": v for m, v in metric_fn(y[va_i], p_va).items()},
                     **{f"train_{m}": v for m, v in metric_fn(y[tr_i], p_tr).items()}})
    res = pd.DataFrame(rows).set_index("fold")
    return (res, oof, caught_all) if record_warnings else (res, oof)


def cross_validate_classifier(make_model, X, y, folds, min_recall=0.80, record_warnings=False):
    """Classifier CV with an honest threshold: in each fold the policy threshold (policy_threshold, recall target
    `min_recall`) is set on the TRAINING rows' predictions and applied unchanged to the validation rows, as a frozen
    threshold would be applied to new schools. Returns per-fold results (val_/train_ ranking metrics, val_ threshold
    metrics, the fold threshold), out-of-fold probabilities and, optionally, the warnings raised."""
    rows, oof, caught_all = [], np.full(len(y), np.nan), []
    for k, (tr_i, va_i) in enumerate(folds):
        model = make_model()
        with warnings.catch_warnings(record=True) as caught:
            if record_warnings:
                warnings.simplefilter("always")
            model.fit(X.iloc[tr_i], y[tr_i])
            p_va = model.predict_proba(X.iloc[va_i])[:, 1]
        caught_all += [(k, str(w.message)) for w in caught]
        p_tr = model.predict_proba(X.iloc[tr_i])[:, 1]
        oof[va_i] = p_va
        t = policy_threshold(y[tr_i], p_tr, min_recall)
        val = classification_metrics(y[va_i], p_va, t)
        rows.append({"fold": k, "threshold": t, **{f"val_{m}": v for m, v in val.items()},
                     **{f"train_{m}": v for m, v in ranking_metrics(y[tr_i], p_tr).items()}})
    res = pd.DataFrame(rows).set_index("fold")
    return (res, oof, caught_all) if record_warnings else (res, oof)


def t_interval(values, level=0.95) -> tuple:
    """t-interval for the mean of fold values (n - 1 degrees of freedom)."""
    v = pd.Series(values)
    half = stats.t.ppf(0.5 + level / 2, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v))
    return v.mean() - half, v.mean() + half


def summarise_regression(res, name) -> dict:
    """Mean +/- SD over folds and a 95% t-interval for the fold mean MAE (notebook 05 layout)."""
    out = {"model": name}
    for m in ["MAE", "RMSE", "R2"]:
        v = res[f"val_{m}"]
        out[f"CV {m}"] = v.mean()
        out[f"CV {m} SD"] = v.std(ddof=1)
    half = stats.t.ppf(0.975, len(res) - 1) * res["val_MAE"].std(ddof=1) / np.sqrt(len(res))
    out["CV MAE 95% CI"] = f"{res['val_MAE'].mean() - half:.3f} to {res['val_MAE'].mean() + half:.3f}"
    out["train MAE"] = res["train_MAE"].mean()
    out["CV/train MAE gap (%)"] = 100 * (res["val_MAE"].mean() / res["train_MAE"].mean() - 1)
    return out


def summarise_folds(res, name, metric_names, ci_metric=None) -> dict:
    """Generic summary: mean and SD over folds of each validation metric, training mean, optional t-interval."""
    out = {"model": name}
    for m in metric_names:
        out[f"CV {m}"] = res[f"val_{m}"].mean()
        out[f"CV {m} SD"] = res[f"val_{m}"].std(ddof=1)
    if ci_metric:
        lo, hi = t_interval(res[f"val_{ci_metric}"])
        out[f"CV {ci_metric} 95% CI"] = f"{lo:.3f} to {hi:.3f}"
        out[f"train {ci_metric}"] = res[f"train_{ci_metric}"].mean()
    return out


def paired_difference(res_a, res_b, metric) -> dict:
    """Fold-paired difference a - b of a validation metric (folds are shared): mean, SD, SE = SD / sqrt(folds)."""
    d = res_a[f"val_{metric}"] - res_b[f"val_{metric}"]
    return {"mean": d.mean(), "SD": d.std(ddof=1), "SE": d.std(ddof=1) / np.sqrt(len(d)), "folds_a_higher": int((d > 0).sum())}


def nested_cv(make, param_grid, X, y, fold_labels, scoring, chosen=None, metric_fn=regression_metrics, method="predict",
              n_jobs=None):
    """Nested CV: hyper-parameters are chosen by GridSearchCV inside each outer training part only (inner folds =
    the remaining fold labels), then the outer fold scores the tuned model. `chosen` maps an output column to a
    parameter name (default: one column per parameter). Returns per-fold results and out-of-fold predictions."""
    chosen = chosen or {p: p for p in param_grid}
    rows, oof = [], np.full(len(y), np.nan)
    for k, (tr_i, va_i) in enumerate(folds_from_labels(fold_labels)):
        gs = GridSearchCV(make(), param_grid, cv=inner_folds(fold_labels, tr_i), scoring=scoring, refit=True, n_jobs=n_jobs)
        gs.fit(X.iloc[tr_i], y[tr_i])
        p_va, p_tr = predict_output(gs, X.iloc[va_i], method), predict_output(gs, X.iloc[tr_i], method)
        oof[va_i] = p_va
        rows.append({"fold": k, **{f"val_{m}": v for m, v in metric_fn(y[va_i], p_va).items()},
                     **{f"train_{m}": v for m, v in metric_fn(y[tr_i], p_tr).items()},
                     **{col: gs.best_params_[p] for col, p in chosen.items()}})
    return pd.DataFrame(rows).set_index("fold"), oof


def grid_search_cv(make, param_grid, X, y, folds, scoring, n_jobs=None):
    """Grid search over all given folds (no refit). Returns (cv_results_ as a DataFrame, best_params_; None when
    `scoring` holds several metrics, where GridSearchCV defines no single best)."""
    gs = GridSearchCV(make(), param_grid, cv=folds, scoring=scoring, refit=False, n_jobs=n_jobs)
    gs.fit(X, y)
    return pd.DataFrame(gs.cv_results_), getattr(gs, "best_params_", None)


# --------------------------------------------------------------------------------------------------------------
# Context-only baselines (model evaluation plan): learned from the training rows of a fold only
# --------------------------------------------------------------------------------------------------------------
def _group_key(X, group_cols):
    cols = list(group_cols)
    key = X[cols[0]].astype(str)
    for c in cols[1:]:
        key = key + " / " + X[c].astype(str)
    return key


class GroupMeanRegressor(BaseEstimator, RegressorMixin):
    """Predicts the training mean of the target in each education level x ownership group (overall training mean
    for a group not seen in training)."""
    def __init__(self, group_cols=("education_level", "school_ownership")):
        self.group_cols = group_cols

    def _key(self, X):
        return _group_key(X, self.group_cols)

    def fit(self, X, y):
        key = self._key(X)
        self.means_ = pd.Series(y, index=X.index).groupby(key.to_numpy()).mean()
        self.overall_ = float(np.mean(y))
        return self

    def predict(self, X):
        key = self._key(X)
        return key.map(self.means_).fillna(self.overall_).to_numpy(float)


class GroupPrevalenceClassifier(BaseEstimator, ClassifierMixin):
    """Predicts P(class 1) = the training prevalence in each education level x ownership group (overall training
    prevalence for a group not seen in training). `predict` flags probabilities >= 0.5."""
    def __init__(self, group_cols=("education_level", "school_ownership")):
        self.group_cols = group_cols

    def fit(self, X, y):
        y = np.asarray(y, float)
        self.classes_ = np.array([0, 1])
        self.prevalence_ = pd.Series(y, index=X.index).groupby(_group_key(X, self.group_cols).to_numpy()).mean()
        self.overall_ = float(np.mean(y))
        return self

    def predict_proba(self, X):
        p = _group_key(X, self.group_cols).map(self.prevalence_).fillna(self.overall_).to_numpy(float)
        return np.column_stack([1 - p, p])

    def predict(self, X):
        return (self.predict_proba(X)[:, 1] >= 0.5).astype(int)


# --------------------------------------------------------------------------------------------------------------
# Cluster bootstrap by school (model evaluation plan §4)
# --------------------------------------------------------------------------------------------------------------
class SchoolBootstrap:
    """Resamples whole schools with replacement. The draws are fixed at construction:
    idx = default_rng(seed).integers(0, S, (n_boot, S)) over the schools in order of first appearance, so every
    model evaluated with the same object is resampled identically (paired comparisons)."""
    def __init__(self, school_ids, n_boot=1000, seed=20251203):
        self.codes, self.schools = pd.factorize(pd.Series(school_ids))
        self.S = len(self.schools)
        self.n_boot = n_boot
        self.idx = np.random.default_rng(seed).integers(0, self.S, (n_boot, self.S))

    def resampled_sums(self, values=None) -> np.ndarray:
        """Per-replicate sum of `values` (row count if None)."""
        per_school = (np.bincount(self.codes, minlength=self.S) if values is None
                      else np.bincount(self.codes, np.asarray(values, float), self.S))
        return per_school[self.idx].sum(1)

    def regression(self, y, p) -> dict:
        """Replicates of MAE, RMSE and R2 (identical arithmetic to notebook 05, commit 771b044)."""
        y = np.asarray(y, float)
        e = y - p
        a = np.vstack([np.bincount(self.codes, np.abs(e), self.S), np.bincount(self.codes, e ** 2, self.S)])
        ys = np.vstack([np.bincount(self.codes, minlength=self.S), np.bincount(self.codes, y, self.S),
                        np.bincount(self.codes, y ** 2, self.S)])
        n, sy, syy = (ys[i][self.idx].sum(1) for i in range(3))
        sae, sse = (a[i][self.idx].sum(1) for i in range(2))
        return {"MAE": sae / n, "RMSE": np.sqrt(sse / n), "R2": 1 - sse / (syy - sy ** 2 / n)}

    def threshold_metrics(self, y, flag) -> dict:
        """Replicates of the threshold metrics (precision, recall, specificity, F1, ...) for fixed 0/1 flags."""
        y, flag = np.asarray(y).astype(bool), np.asarray(flag).astype(bool)
        tp, fp, fn, tn = (self.resampled_sums((a & b).astype(float)) for a, b in
                          [(y, flag), (~y, flag), (y, ~flag), (~y, ~flag)])
        return rates_from_counts(tp, fp, fn, tn)

    def ranking_metrics(self, y, prob) -> dict:
        """Replicates of ROC-AUC, PR-AUC and Brier score: each replicate weights a row by how often its school
        was drawn."""
        y, prob = np.asarray(y, int), np.asarray(prob, float)
        out = {"ROC_AUC": [], "PR_AUC": [], "Brier": []}
        for b in range(self.n_boot):
            w = np.bincount(self.idx[b], minlength=self.S)[self.codes]
            keep = w > 0
            yb, pb, wb = y[keep], prob[keep], w[keep]
            out["ROC_AUC"].append(roc_auc_score(yb, pb, sample_weight=wb))
            out["PR_AUC"].append(average_precision_score(yb, pb, sample_weight=wb))
            out["Brier"].append(np.average((pb - yb) ** 2, weights=wb))
        return {k: np.asarray(v) for k, v in out.items()}


def percentile_ci(values, level=0.95, fmt=None):
    """Percentile interval of bootstrap replicates; a 'lo to hi' string if fmt (e.g. '.3f') is given."""
    lo, hi = np.percentile(values, 50 - 50 * level), np.percentile(values, 50 + 50 * level)
    return f"{lo:{fmt}} to {hi:{fmt}}" if fmt else (lo, hi)


def subgroup_regression_table(frame, resid, by, n_boot=1000, seed=20251203, min_schools=30, boot=True) -> pd.DataFrame:
    """MAE and mean residual (bias: + = under-prediction) per subgroup, with 95% cluster-bootstrap CIs by school
    (a fresh generator with the same seed per subgroup; notebook 05 arithmetic)."""
    rows = []
    for g, part in frame.groupby(by):
        r = resid[part.index.to_numpy()]
        c, u = pd.factorize(part["school_id"])
        n_s = len(u)
        row = {by: g, "rows": len(part), "schools": n_s, "MAE": np.abs(r).mean(), "mean residual": r.mean(),
               "RMSE": np.sqrt(np.mean(r ** 2))}
        if boot and n_s >= min_schools:
            sa, se, sn = np.bincount(c, np.abs(r), n_s), np.bincount(c, r, n_s), np.bincount(c, minlength=n_s)
            idx = np.random.default_rng(seed).integers(0, n_s, (n_boot, n_s))
            mae_b, bias_b = sa[idx].sum(1) / sn[idx].sum(1), se[idx].sum(1) / sn[idx].sum(1)
            row["MAE 95% CI"] = f"{np.percentile(mae_b, 2.5):.2f} to {np.percentile(mae_b, 97.5):.2f}"
            row["bias 95% CI"] = f"{np.percentile(bias_b, 2.5):.2f} to {np.percentile(bias_b, 97.5):.2f}"
            row["bias_lo"], row["bias_hi"] = np.percentile(bias_b, 2.5), np.percentile(bias_b, 97.5)
        elif n_s < min_schools:
            row["MAE 95% CI"] = row["bias 95% CI"] = f"too few schools (< {min_schools})"
        rows.append(row)
    return pd.DataFrame(rows).set_index(by)
