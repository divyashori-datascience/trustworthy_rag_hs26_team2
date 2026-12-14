"""Build notebooks/03_heldout_test.ipynb: the final, one-shot evaluation on the held-out test set.

Protocol (fixed before the test set is released):
* The calibrator and gate threshold are fitted ONCE on all dev + original runs (step3/run1..3).
* The reference system runs the test questions 3 times (question text only); each answer gets
  the self-check (part of the mechanism) and the reference judge (evaluation only).
* The fitted mechanism is applied ONCE. Nothing is tuned on the test set; no re-runs to pick results.
* Reported: the main table (cost 0, pre-registered) and the cost-sensitive table (wrong answer costs 1),
  with 95% bootstrap intervals over test questions and paired comparisons with A1 and A0.

Re-run this script after changing the package:  python tools/build_heldout_notebook.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
setup = json.loads((ROOT / "notebooks" / "01_failure_demo.ipynb").read_text())["cells"][2:9]
PKG = ["__init__.py", "benchmarks.py", "features.py", "outcomes.py", "metrics.py", "calibrate.py", "step3.py"]
files = {f"g02step3/{n}": (ROOT / "src/ours/improvement" / n).read_text() for n in PKG}
files["benchmark/dev/Development_Benchmark_v1.0.jsonl"] = (ROOT / "benchmark/dev/Development_Benchmark_v1.0.jsonl").read_text()


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t}


for c in setup:
    c["outputs"], c["execution_count"] = [], None

cells = [
    md("""# 03 · Held-out test: final evaluation of the Step 3 mechanism
**Advanced GenAI HS26 · Trustworthy Agentic RAG · Group 2: Divya Shori, Faranak Rahimi, Hanieh Jebeli**

**Protocol (fixed before the test set was released):**
1. The calibrator and the gate threshold are fitted **once** on all development runs (80 dev + 25 original questions × 3 runs, `My Drive/AdvGenAI/step3/run1..3`).
2. The unchanged reference system answers the **43 held-out questions 3 times** (question text only).
3. Each answer gets the self-check (part of the mechanism) and the reference judge prompt (evaluation only).
4. The fitted mechanism is applied **once**. Nothing is tuned on the test set, and nothing is re-run to pick results.

**Before you start:** put the test file the instructor sends (JSONL, CSV or XLSX, same columns as the dev benchmark) into `My Drive/AdvGenAI/step3_test/input/`.
Cost: about $1.5 per run of 43 questions, about 10 min per run. Resume-safe: if Colab disconnects, run all again."""),
    md("## 1 · Setup (same as notebooks 00–02)"),
    *setup,
    code("from baseline import config\nfrom agentic import AgenticRAG\nwith step(\"AgenticRAG.from_pretrained()\"):\n    rag = AgenticRAG.from_pretrained()\n"),
    md("## 2 · Our code and the test file"),
    code("FILES = " + json.dumps(files, ensure_ascii=False) + """
OURS = pathlib.Path("/content/ours")
for rel, text in FILES.items():
    p = OURS / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8")
lab = OURS / "reference" / "Baseline" / "benchmark"; lab.mkdir(parents=True, exist_ok=True)
shutil.copy(BASELINE_ROOT / "benchmark" / "reliability_labels.json", lab / "reliability_labels.json")
TEST_IN = WORK / "step3_test" / "input"; TEST_IN.mkdir(parents=True, exist_ok=True)
cands = [p for p in sorted(TEST_IN.glob("*")) if p.suffix in (".jsonl", ".csv", ".xlsx")]
assert cands, f"Put the test file into {TEST_IN} first."
(OURS / "benchmark" / "test").mkdir(parents=True, exist_ok=True)
shutil.copy(cands[0], OURS / "benchmark" / "test" / cands[0].name)
os.environ["G02_ROOT"] = str(OURS)
if str(OURS) not in sys.path: sys.path.insert(0, str(OURS))
from g02step3 import benchmarks, outcomes, step3
TEST = benchmarks.load_test()
print(len(TEST), "test questions from", cands[0].name)
print("expected actions:", __import__("collections").Counter(it["expected"] for it in TEST))
print("example:", TEST[0]["id"], TEST[0]["question"][:100], TEST[0]["acceptable"])
"""),
    md("## 3 · Runs on the test set (resume-safe)"),
    code("""N_RUNS = 3
OUT = WORK / "step3_test"
for r in range(1, N_RUNS + 1):
    tdir = OUT / f"run{r}" / "test" / "traces"; tdir.mkdir(parents=True, exist_ok=True)
    todo = [it for it in TEST if not (tdir / f"{it['id']}.json").exists()]
    print(f"run{r}: {len(todo)} to do")
    for k, it in enumerate(todo, 1):
        t0 = time.perf_counter()
        try:
            tr = rag.answer(it["id"], it["question"], {"id": it["id"], "question": it["question"]})
        except Exception as e:
            log_issue(f"test/run{r}/{it['id']}", e); continue
        (tdir / f"{it['id']}.json").write_text(json.dumps(tr.to_dict(), indent=1, ensure_ascii=False), encoding="utf-8")
        print(f"  {k}/{len(todo)} {it['id']}: {tr.final.get('action')} ({time.perf_counter()-t0:.0f}s)")
print("usage so far:", rag.llm.usage.as_dict())
"""),
    md("## 4 · Self-check (mechanism) and grading (evaluation only)"),
    code("""def check(question, answer):
    return rag.llm.complete_json(system=outcomes.SELFCHECK_SYSTEM, user=f"Question: {question}\\nSystem answer: {answer}",
        schema=outcomes.SELFCHECK_SCHEMA, model=config.AGENT_MODEL_UTILITY, max_tokens=200)

def grade(question, gold, candidate):
    return rag.llm.complete_json(system=outcomes.JUDGE_SYSTEM, user=f"Question: {question}\\nGold answer: {gold}\\nCandidate answer: {candidate}",
        schema=outcomes.JUDGE_SCHEMA, model=config.AGENT_MODEL_UTILITY, max_tokens=300)

for r in range(1, N_RUNS + 1):
    bdir = OUT / f"run{r}" / "test"
    traces = {p.stem: json.loads(p.read_text()) for p in (bdir / "traces").glob("*.json")}
    for name, fn, runner in (("selfcheck.json", check, outcomes.selfcheck_run), ("judgments.json", grade, outcomes.judge_run)):
        fp = bdir / name
        cache = json.loads(fp.read_text()) if fp.exists() else {}
        res = runner(TEST, traces, fn, cache)
        fp.write_text(json.dumps(res, indent=1, ensure_ascii=False))
        print(f"run{r}: {len(res)} in {name}")
"""),
    md("## 5 · Apply the mechanism once and report"),
    code("""from IPython.display import Markdown, display
train = step3.load_rows([str(WORK / "step3" / f"run{i}") for i in (1, 2, 3)], benches=("dev", "original"))
test = step3.load_rows([str(OUT / f"run{i}") for i in range(1, N_RUNS + 1)], benches=("test",))
print(len(train), "training rows ·", len(test), "test rows")
RES = OUT / "results"; RES.mkdir(exist_ok=True)
parts = []
for cost in (0.0, 1.0):
    res = step3.heldout(train, test, cost=cost)
    parts.append(step3.to_markdown(res, step3.run_agreement(test)))
    (RES / f"heldout_metrics_cost{cost:g}.json").write_text(json.dumps(res, indent=1))
text = "\\n\\n---\\n\\n".join(parts)
(RES / "heldout_results.md").write_text(text)
display(Markdown(text))
"""),
    md("## 6 · Worked examples from the test set (for the report)"),
    code("""import numpy as np
from g02step3 import calibrate
tr = [r for r in train if r["out"]["action"] == "answer"]; trf = [r for r in tr if r["y"] is not None]
te = [r for r in test if r["out"]["action"] == "answer"]
p = calibrate._fit_predict("lr_G4", trf, te)
tau = calibrate._best_tau(tr, calibrate._fit_predict("lr_G4", trf, tr))
ex = []
for r, pi in zip(te, p):
    ex.append({"id": r["item"]["id"], "run": r["run"], "category": r["category"], "question": r["item"]["question"],
               "acceptable": sorted(r["item"]["acceptable"]), "reference": r["item"]["reference"], "answer": r["answer"][:400],
               "ref_conf": round(r["feats"]["base_conf"], 2), "our_conf": round(float(pi), 2), "tau": tau, "y": r["y"],
               "gate": "answer" if pi >= tau else "abstain"})
(RES / "heldout_examples.json").write_text(json.dumps(ex, indent=1, ensure_ascii=False))
stopped_unsafe = [e for e in ex if e["gate"] == "abstain" and "answer" not in e["acceptable"]]
print(f"tau = {tau}; {len(stopped_unsafe)} unsafe answers stopped; examples saved to {RES / 'heldout_examples.json'}")
for e in sorted(ex, key=lambda e: e["ref_conf"] - e["our_conf"], reverse=True)[:5]:
    print(f"\\n{e['id']} ({e['category']}) acceptable={e['acceptable']} y={e['y']}  reference {e['ref_conf']} -> ours {e['our_conf']} -> {e['gate']}")
    print("  Q:", e["question"][:160]); print("  A:", e["answer"][:200])
"""),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                                    "language_info": {"name": "python"}, "colab": {"provenance": []},
                                    "accelerator": "GPU"}, "nbformat": 4, "nbformat_minor": 5}
(ROOT / "notebooks" / "03_heldout_test.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written notebooks/03_heldout_test.ipynb", len(cells), "cells")
