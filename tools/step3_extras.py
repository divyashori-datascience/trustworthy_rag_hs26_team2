"""Extra analyses for the final report (all on the saved runs, no model calls).

1. Cost-sensitive scoring: a wrong answer costs 0 (main metric), 0.5 or 1.
2. Baselines: self-check alone (B1), run consistency alone (B2), full + consistency (B3).
3. AUROC with partially correct answers counted as positives (in every table).
4. Coefficient stability of the full calibrator across 10 family-grouped folds.
5. The self-check against the human labels of the judge check (circularity check).

Usage:  python tools/step3_extras.py RUN_DIR [RUN_DIR ...] --out results/step3_dev_runs
"""
import argparse
import csv
import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.ours.improvement import calibrate, step3  # noqa: E402

METHODS = ["as_is", "baseline", "platt", "lr_SC", "lr_CONS", "lr_G3", "lr_G4", "lr_noHedge", "lr_G4C", "lr_G4+clarify"]
SHORT = ["ece", "auroc", "auroc_partial", "aurc", "reliability_score", "unsafe_per_run", "withheld_good_per_run", "answered_share"]


def table(res, bench="dev"):
    R = res["by_bench"][bench]
    L = ["| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |",
         "|---|---|---|---|---|---|---|---|---|"]
    for m in res["methods"]:
        r = R[m]
        f = lambda k: "–" if r[k] != r[k] or (m == "as_is" and k in ("ece", "auroc", "auroc_partial", "aurc")) else f"{r[k]:.3g}"
        ci = r["ci95"]["reliability_score"]
        L.append(f"| {step3.LABEL[m]} | {f('ece')} | {f('auroc')} | {f('auroc_partial')} | {f('aurc')} | "
                 f"{r['reliability_score']:.3f} [{ci[0]:.2f}, {ci[1]:.2f}] | {r['unsafe_per_run']:.2f} | "
                 f"{f('withheld_good_per_run')} | {r['answered_share']:.2f} |")
    for m in ("lr_G4", "lr_SC", "lr_G4+clarify"):
        if m in R:
            d0, d1 = R[m]["diff_ci95"].get("as_is", {}), R[m]["diff_ci95"].get("baseline", {})
            L.append(f"\n- **{step3.LABEL[m]}** vs A0: reliability {d0.get('reliability_score')}, unsafe/run {d0.get('unsafe_per_run')}"
                     + (f"; vs A1: AUROC {d1.get('auroc')}, AURC {d1.get('aurc')}, reliability {d1.get('reliability_score')}" if d1 else ""))
    return "\n".join(L)


def selfcheck_vs_humans(rows, csv_path):
    """Agreement of the self-check (no gold answer) with judge and human labels on the
    20 judge-check cases. Reported in the report as a circularity check."""
    if not pathlib.Path(csv_path).exists():
        return "judge_check.csv not found"
    key = {(r["run"], r["item"]["id"]): r for r in rows}
    sc_map = {1.0: "correct", 0.5: "partially_correct", 0.0: "incorrect"}
    L = ["| Case | Question | Self-check (no gold) | LLM judge | Human (adjudicated) |", "|---|---|---|---|---|"]
    agree_j = agree_h = n = 0
    for c in csv.DictReader(open(csv_path, encoding="utf-8")):
        qid = c["question_id"] if c["benchmark"] == "dev" else str(c["question_id"])
        r = key.get((c["run"], qid))
        if r is None:
            continue
        sc = sc_map.get(r["feats"]["selfcheck"], "?")
        n += 1
        agree_j += sc == c["llm_judge"]
        agree_h += sc == c["rater2_divya"]
        L.append(f"| {c['case']} | {c['benchmark']} {qid} | {sc} | {c['llm_judge']} | {c['rater2_divya']} |")
    L.append(f"\nSelf-check = judge on {agree_j}/{n}; self-check = human label on {agree_h}/{n}.")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("runs", nargs="+")
    ap.add_argument("--out", default="results/step3_dev_runs")
    ap.add_argument("--judge-csv", default="results/step3_dev_runs/judge_check.csv")
    a = ap.parse_args()
    rows = step3.load_rows(a.runs, benches=("dev", "original"))
    md = ["# Step 3: extra analyses for the final report", "",
          "All on the saved runs (3 × (80 + 25) questions), no model calls. "
          "`python tools/step3_extras.py run1 run2 run3`.", ""]
    for cv in ("question", "family10"):
        for cost in (0.0, 0.5, 1.0):
            res = step3.evaluate(rows, methods=METHODS, cv=cv, cost=cost)
            md += [f"## dev · {'leave-one-question-out' if cv == 'question' else 'family-grouped 10-fold'} · wrong answer costs {cost:g}", "",
                   table(res), ""]
            print(f"done {cv} cost={cost}", flush=True)
    md += ["## Coefficient stability (A6, standardised, 10 family-grouped folds)", "",
           "| Feature | Mean | SD | Folds with same sign |", "|---|---|---|---|"]
    for k, v in calibrate.coefficients(rows, "lr_G4", "family10").items():
        md.append(f"| {k} | {v['mean']:+.2f} | {v['sd']:.2f} | {v['same_sign']:.0%} |")
    md += ["", "## Self-check vs judge vs human labels (20 judge-check cases)", "", selfcheck_vs_humans(rows, a.judge_csv)]
    text = "\n".join(md)
    pathlib.Path(a.out).mkdir(parents=True, exist_ok=True)
    (pathlib.Path(a.out) / "extras.md").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
