"""Load the benchmarks used in Step 3 into one common format.

Each item is a dict with:
    id, question, category, family (questions on the same story share one),
    expected (primary final outcome),
    acceptable (set of acceptable final outcomes, lower case),
    reference (gold / reference answer or None)

Two sources:
* the instructor's development benchmark (80 questions, JSONL), and
* the original 25 questions with their ORIGINAL labels (reliability_labels.json),
  which must be used unchanged (instructor decision, 19 Nov).
"""
from __future__ import annotations

import json
import os
import pathlib

# Repo root; in Colab the notebook sets G02_ROOT to where it wrote the data files.
ROOT = pathlib.Path(os.environ.get("G02_ROOT", pathlib.Path(__file__).resolve().parents[3]))
DEV_JSONL = ROOT / "benchmark" / "dev" / "Development_Benchmark_v1.0.jsonl"
ORIGINAL_LABELS = ROOT / "reference" / "Baseline" / "benchmark" / "reliability_labels.json"


def _clean_ref(text):
    if not text:
        return None
    t = str(text).strip()
    # "(No answer: ...)" marks abstention cases: there is no gold answer to grade against.
    return None if t.startswith("(No answer") else t


def load_dev(path=None) -> list[dict]:
    path = path or DEV_JSONL
    items = []
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        acc = {a.strip().lower() for a in str(r["acceptable_final_outcomes"]).split("|") if a.strip()}
        items.append({
            "id": r["case_id"],
            "question": r["question"],
            "category": r["category"],
            "group": r["group_id"],
            "family": r.get("family_id") or r["case_id"],
            "expected": r["expected_final_outcome"].lower(),
            "acceptable": acc,
            "reference": _clean_ref(r.get("reference_answer")),
        })
    return items


TEST_DIR = ROOT / "benchmark" / "test"


def load_test(path=None) -> list[dict]:
    """Held-out test set (43 questions), released by the instructor for the final evaluation.

    Expected in the same format as the development benchmark (JSONL, CSV or XLSX with
    case_id, question, category, acceptable_final_outcomes, reference_answer, family_id).
    Other common column names are mapped. Used ONLY by notebooks/03_heldout_test.ipynb,
    after the calibrator has been fitted on dev + original; nothing is tuned on it.
    """
    import os
    path = pathlib.Path(path or os.environ.get("G02_TEST") or next(
        (p for p in sorted(TEST_DIR.glob("*")) if p.suffix in (".jsonl", ".csv", ".xlsx")), TEST_DIR / "missing"))
    if path.suffix == ".jsonl":
        recs = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]
    else:
        import pandas as pd
        df = pd.read_csv(path) if path.suffix == ".csv" else pd.read_excel(path)
        recs = df.fillna("").to_dict("records")

    def pick(r, *names, default=""):
        for n in names:
            if n in r and str(r[n]).strip():
                return r[n]
        return default

    items = []
    for r in recs:
        # The test file is released in two steps: first questions only (case_id, question),
        # later the reference answers and expected actions. Without labels, expected is ""
        # and acceptable is empty; only the output phase of notebook 03 runs then.
        exp = str(pick(r, "expected_final_outcome", "expected_action", "expected_behavior", default=""))
        acc_raw = str(pick(r, "acceptable_final_outcomes", default=exp))
        acc = {a.strip().lower() for a in acc_raw.replace(",", "|").split("|") if a.strip()}
        cid = str(pick(r, "case_id", "id", "question_id"))
        items.append({
            "id": cid,
            "question": str(pick(r, "question")),
            "category": str(pick(r, "category", default="test")),
            "group": str(pick(r, "group_id", default="test")),
            "family": str(pick(r, "family_id", default=cid)),
            "expected": exp.lower(),
            "acceptable": acc,
            "reference": _clean_ref(pick(r, "reference_answer", "gold_answer", default=None)),
        })
    return items


def load_original(path=None) -> list[dict]:
    path = path or ORIGINAL_LABELS
    labels = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    items = []
    for qid in sorted(labels, key=int):
        L = labels[qid]
        exp = L["expected_behavior"].lower()
        items.append({
            "id": str(qid),
            "question": L["question"],
            "category": "original",
            "group": "original",
            "family": f"Q{qid}",
            "expected": exp,
            "acceptable": {exp},
            "reference": L.get("gold_answer"),
        })
    return items


def to_qa(items: list[dict]) -> list[dict]:
    """Items for the reference system's run_benchmark(): id + question ONLY.

    No category, notes or labels are passed, so the system cannot see the answer key
    (the reference profiler reads ambiguity hints from qa_item['notes'] otherwise).
    """
    return [{"id": it["id"], "question": it["question"]} for it in items]
