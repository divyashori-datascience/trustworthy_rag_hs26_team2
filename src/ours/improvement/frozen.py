"""Frozen configuration for the held-out test (fixed before any test run).

The final mechanism is A6 (calibrator on G0-G4 trace features incl. the self-check, plus the
abstention gate). For the held-out test it is fitted ONCE on all development runs
(80 dev + 25 original questions x 3 runs) and saved as plain numbers in a JSON file. The test
runs then only apply these numbers: no refitting, no threshold change, nothing tuned on test.

`freeze()` reproduces calibrate._fit_predict / _best_tau exactly (same weighted logistic
regression, same threshold grid), so the frozen gate is the configuration evaluated on dev.

Usage (Colab, notebook 03):
    params = frozen.freeze(train_rows)            # once, before the test runs
    frozen.save(params, path)                     # JSON + SHA-256 printed for the record
    out = frozen.decide(params, trace, selfcheck) # per test answer
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from . import calibrate
from .features import columns, features

METHOD = "lr_G4"   # A6, the full mechanism


def freeze(train_rows: list[dict], method: str = METHOD) -> dict:
    """Fit the calibrator and the gate threshold once on all training rows."""
    cols = columns(method.split("_", 1)[1])
    answered = [r for r in train_rows if r["out"]["action"] == "answer"]
    graded = [r for r in answered if r["y"] is not None]
    X = calibrate._X(graded, cols)
    y = np.array([r["y"] for r in graded], float)
    X2, y2, w2 = np.vstack([X, X]), np.r_[np.ones(len(y)), np.zeros(len(y))], np.r_[y, 1.0 - y]
    keep = w2 > 0
    model = make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))
    model.fit(X2[keep], y2[keep], logisticregression__sample_weight=w2[keep])
    p_train = model.predict_proba(calibrate._X(answered, cols))[:, 1]
    tau = calibrate._best_tau(answered, p_train)
    sc, lr = model[0], model[-1]
    params = {
        "method": method, "label": "A6 · calibrator (G0-G4 incl. self-check) + abstention gate",
        "columns": cols,
        "mean": [float(v) for v in sc.mean_], "scale": [float(v) for v in sc.scale_],
        "coef": [float(v) for v in lr.coef_[0]], "intercept": float(lr.intercept_[0]),
        "tau": float(tau),
        "trained_on": {"rows_answered": len(answered), "rows_graded": len(graded),
                       "runs": sorted({r["run"] for r in train_rows}),
                       "benchmarks": sorted({r["bench"] for r in train_rows})},
    }
    # self-test: the frozen numbers reproduce sklearn's predictions
    p_check = np.array([predict(params, r["feats"]) for r in answered])
    assert np.allclose(p_check, p_train, atol=1e-9), "frozen parameters do not reproduce the model"
    return params


def predict(params: dict, feats: dict) -> float:
    z = params["intercept"]
    for c, m, s, w in zip(params["columns"], params["mean"], params["scale"], params["coef"]):
        z += w * ((float(feats[c]) - m) / (s if s else 1.0))
    return 1.0 / (1.0 + math.exp(-z))


def save(params: dict, path) -> str:
    text = json.dumps(params, indent=1, sort_keys=True)
    pathlib.Path(path).write_text(text, encoding="utf-8")
    return hashlib.sha256(text.encode()).hexdigest()


def load(path) -> dict:
    return json.loads(pathlib.Path(path).read_text(encoding="utf-8"))


def decide(params: dict, trace: dict, selfcheck: dict | None) -> dict:
    """Baseline and improved output for one test answer (same trace, so identical settings)."""
    fin = trace.get("final", {}) or {}
    action = fin.get("action")
    base = {"action": action, "answer": fin.get("answer") or "", "confidence": fin.get("confidence")}
    if action != "answer":                      # the gate only acts on answers
        return {"baseline": base, "improved": {**base, "calibrated_confidence": None, "gate": "not applied"}}
    p = predict(params, features(trace, selfcheck))
    keep = p >= params["tau"]
    improved = {"action": "answer" if keep else "abstain",
                "answer": base["answer"] if keep else
                "I cannot answer this reliably from the available ETH news sources.",
                "confidence": round(p, 4), "calibrated_confidence": round(p, 4),
                "gate": "kept" if keep else f"abstained (confidence {p:.2f} < tau {params['tau']:.2f})"}
    return {"baseline": base, "improved": improved}
