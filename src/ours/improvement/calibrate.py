"""Calibrators and the abstention gate, evaluated leave-one-question-out.

Every prediction for a question comes from a model that never saw that question,
in any run (folds are grouped by question id across runs). The gate threshold is
also chosen inside each training fold, so no number is tuned on the row it scores.

Methods (the ablation ladder):
    baseline   the reference system's own confidence, unchanged
    platt      logistic regression on the baseline confidence only
    isotonic   isotonic regression on the baseline confidence only
    lr_G1      logistic regression on G0+G1 (existing signals)
    lr_G2      + G2 (process signals)
    lr_G3      + G3 (answer-text signals, hand-written hedge list)
    lr_G4      + G4 (LLM self-check)                      <- full mechanism
    lr_noHedge G0+G1+G2+G4, i.e. full mechanism WITHOUT the hand-written hedge list
    lr_SC      the LLM self-check alone (is one verification call enough?)
    lr_CONS    run consistency alone (sampling-style uncertainty; needs ~3 runs per question)
    lr_G4C     full mechanism + run consistency

Gate routing (A8, "clarify branch"): with route=True, an answer the gate stops becomes
CLARIFY instead of ABSTAIN when the reference profiler flagged the question as ambiguous
(feature "ambiguous", already in every trace). The threshold is then chosen for this
routed policy, inside the fold as before.
"""
from __future__ import annotations

import numpy as np
from sklearn.isotonic import IsotonicRegression
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from .features import columns

METHODS = ["baseline", "platt", "isotonic", "lr_G1", "lr_G2", "lr_G3", "lr_G4", "lr_noHedge"]
# Extra baselines / extension (final report): self-check alone, run consistency alone,
# full mechanism + run consistency.
EXTRA = ["lr_SC", "lr_CONS", "lr_G4C"]
TAU_GRID = np.round(np.linspace(0.0, 1.0, 41), 3)


def _X(rows, cols):
    return np.array([[r["feats"][c] for c in cols] for r in rows], float)


def _fit_predict(method, train, test):
    if method == "baseline":
        return np.array([r["feats"]["base_conf"] for r in test], float)
    ytr = np.array([r["y"] for r in train], float)
    if method == "isotonic":
        iso = IsotonicRegression(y_min=0.0, y_max=1.0, out_of_bounds="clip")
        iso.fit([r["feats"]["base_conf"] for r in train], ytr)
        return iso.predict([r["feats"]["base_conf"] for r in test])
    cols = ["base_conf"] if method == "platt" else columns(method.split("_", 1)[1])
    Xtr = _X(train, cols)
    # graded labels: each row becomes a positive (weight y) and a negative (weight 1-y)
    X2 = np.vstack([Xtr, Xtr])
    y2 = np.r_[np.ones(len(ytr)), np.zeros(len(ytr))]
    w2 = np.r_[ytr, 1.0 - ytr]
    keep = w2 > 0
    if len(set(y2[keep])) < 2:          # degenerate fold: predict the base rate
        return np.full(len(test), float(ytr.mean()))
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    model.fit(X2[keep], y2[keep], logisticregression__sample_weight=w2[keep])
    return model.predict_proba(_X(test, cols))[:, 1]


def fallback_score(r, route=False):
    """Value of the row if the gate stops the answer: abstain, or clarify when routed."""
    if route and r["feats"].get("ambiguous", 0) >= 0.5:
        return r["out"]["score_clarify"]
    return r["out"]["score_abstain"]


def _best_tau(rows, p, route=False):
    """Threshold that maximises the mean end-to-end score on these answered rows."""
    sa = np.array([r["out"]["score_answer"] for r in rows])
    sb = np.array([fallback_score(r, route) for r in rows])
    best, best_val = 0.0, -1.0
    for tau in TAU_GRID:
        val = np.where(p >= tau, sa, sb).mean()
        if val > best_val + 1e-12:
            best, best_val = float(tau), val
    return best


def _folds(rows, answered, cv, k=10, seed=0):
    """Test folds as lists of row indices.

    cv="question": one fold per question (all runs of it), i.e. leave-one-question-out.
    cv="family10": questions on the same story (family_id) always stay in the same fold;
    families are shuffled once and spread over k folds.
    """
    if cv == "question":
        keys = sorted({rows[i]["qid"] for i in answered})
        return [[i for i in answered if rows[i]["qid"] == q] for q in keys]
    fams = sorted({rows[i]["family"] for i in answered})
    order = np.random.default_rng(seed).permutation(len(fams))
    fold_of = {fams[j]: n % k for n, j in enumerate(order)}
    return [f for f in ([i for i in answered if fold_of[rows[i]["family"]] == f] for f in range(k)) if f]


def out_of_fold(rows: list[dict], method: str, cv: str = "question", route: bool = False) -> dict:
    """Out-of-fold confidence and gate threshold for every ANSWERED row.

    rows: dicts with keys qid, family, feats, out (from outcomes.outcome), y (graded or None).
    Returns {row_index: (p, tau)}.
    """
    answered = [i for i, r in enumerate(rows) if r["out"]["action"] == "answer"]
    res = {}
    for test_idx in _folds(rows, answered, cv):
        held = set(test_idx)
        train_all = [i for i in answered if i not in held]
        train_fit = [rows[i] for i in train_all if rows[i]["y"] is not None]
        test = [rows[i] for i in test_idx]
        p_test = _fit_predict(method, train_fit, test)
        # threshold chosen on the training fold's own (in-sample) predictions
        p_train = _fit_predict(method, train_fit, [rows[i] for i in train_all])
        tau = _best_tau([rows[i] for i in train_all], p_train, route)
        for i, p in zip(test_idx, p_test):
            res[i] = (float(p), tau)
    return res


def coefficients(rows: list[dict], method: str = "lr_G4", cv: str = "family10") -> dict:
    """Standardised LR coefficients fitted on each training fold: mean, sd and the share of
    folds with the same sign as the mean (stability check, ~20 features on ~140 answers)."""
    cols = columns(method.split("_", 1)[1])
    answered = [i for i, r in enumerate(rows) if r["out"]["action"] == "answer"]
    coefs = []
    for test_idx in _folds(rows, answered, cv):
        held = set(test_idx)
        train = [rows[i] for i in answered if i not in held and rows[i]["y"] is not None]
        ytr = np.array([r["y"] for r in train], float)
        Xtr = _X(train, cols)
        X2, y2, w2 = np.vstack([Xtr, Xtr]), np.r_[np.ones(len(ytr)), np.zeros(len(ytr))], np.r_[ytr, 1 - ytr]
        keep = w2 > 0
        model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
        model.fit(X2[keep], y2[keep], logisticregression__sample_weight=w2[keep])
        coefs.append(model[-1].coef_[0])
    C = np.array(coefs)
    m, sd = C.mean(0), C.std(0)
    same = (np.sign(C) == np.sign(m)).mean(0)
    order = np.argsort(-np.abs(m))
    return {cols[j]: {"mean": round(float(m[j]), 3), "sd": round(float(sd[j]), 3),
                      "same_sign": round(float(same[j]), 2)} for j in order}


def loqo(rows: list[dict], method: str) -> dict:
    """Leave-one-question-out (the main evaluation)."""
    return out_of_fold(rows, method, "question")
