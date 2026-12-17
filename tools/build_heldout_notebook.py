"""Build notebooks/03_heldout_test.ipynb: the held-out test, in the instructor's two phases.

Phase A (17-20 Dec, questions only): freeze the configuration, run the unchanged reference
system 3 times on the 43 test questions, self-check every answer, apply the FROZEN gate, and
write baseline + improved outputs with decision traces for submission.
Phase B (from 21 Dec, labels released): grade with the reference judge prompt and evaluate.

Nothing is tuned on the test set: the calibrator and threshold are fitted once on all
development runs (code at main@588c81f, 13 Dec, before the test questions were released) and
saved as frozen.json with its SHA-256; Phase A only applies those numbers.

Re-run after changing the package:  python tools/build_heldout_notebook.py
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
setup = json.loads((ROOT / "notebooks" / "01_failure_demo.ipynb").read_text())["cells"][2:9]
PKG = ["__init__.py", "benchmarks.py", "features.py", "outcomes.py", "metrics.py", "calibrate.py", "step3.py", "frozen.py"]
files = {f"g02step3/{n}": (ROOT / "src/ours/improvement" / n).read_text() for n in PKG}
files["benchmark/dev/Development_Benchmark_v1.0.jsonl"] = (ROOT / "benchmark/dev/Development_Benchmark_v1.0.jsonl").read_text()


def md(t):
    return {"cell_type": "markdown", "metadata": {}, "source": t}


def code(t):
    return {"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": t}


for c in setup:
    c["outputs"], c["execution_count"] = [], None

cells = [
    md("""# 03 · Held-out test (43 questions)
**Advanced GenAI HS26 · Trustworthy Agentic RAG · Group 2: Divya Shori, Faranak Rahimi, Hanieh Jebeli**

Follows the instructor's schedule:

| Phase | When | What |
|---|---|---|
| **A · outputs** | 17–20 Dec | freeze the configuration → run the unchanged reference system **3×** on the 43 questions → self-check → apply the **frozen** gate → write baseline and improved outputs with decision traces (email by 20 Dec, 23:59) |
| **B · evaluation** | from 21 Dec | add the released reference answers and expected actions → grade → evaluate (main metric, cost-sensitive, without our own questions) |

**Rules:**
- **Configuration frozen:** the calibrator and threshold are fitted once on the development runs, with code from main@588c81f (13 Dec), before the test release.
- **Nothing tuned on the test set**, and no re-runs to pick results.
- **Same runs, same settings for both systems:** the improved output is the baseline trace plus our gate.
- **Our own questions:** G02-003, G02-004 and G02-010 were written by our group. This is disclosed, and results are reported with and without them.

**Before you start:** put the test file (`Test_Execution_ONLY_v1.0.csv`) into `My Drive/AdvGenAI/step3_test/input/`. In Phase B, put the released labels file into `My Drive/AdvGenAI/step3_test/labels/`.
Cost: about $1.5 per run of 43 questions plus self-checks. Resume-safe: if Colab disconnects, run all again."""),
    md("## 1 · Setup (same as notebooks 00–02)"),
    *setup,
    code("from baseline import config\nfrom agentic import AgenticRAG\nwith step(\"AgenticRAG.from_pretrained()\"):\n    rag = AgenticRAG.from_pretrained()\n"),
    md("## 2 · Our code and the test questions"),
    code("FILES = " + json.dumps(files, ensure_ascii=False) + """
OURS = pathlib.Path("/content/ours")
for rel, text in FILES.items():
    p = OURS / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text, encoding="utf-8")
lab = OURS / "reference" / "Baseline" / "benchmark"; lab.mkdir(parents=True, exist_ok=True)
shutil.copy(BASELINE_ROOT / "benchmark" / "reliability_labels.json", lab / "reliability_labels.json")
OUT = WORK / "step3_test"
TEST_IN = OUT / "input"; TEST_IN.mkdir(parents=True, exist_ok=True)
cands = [p for p in sorted(TEST_IN.glob("*")) if p.suffix in (".jsonl", ".csv", ".xlsx")]
if not cands:   # also accept the file dropped next to the dev runs
    for p in sorted((WORK / "step3").glob("Test_Execution*")):
        shutil.copy(p, TEST_IN / p.name); cands = [TEST_IN / p.name]
assert cands, f"Put the test file into {TEST_IN} first."
os.environ["G02_ROOT"] = str(OURS); os.environ["G02_TEST"] = str(cands[0])
if str(OURS) not in sys.path: sys.path.insert(0, str(OURS))
from g02step3 import benchmarks, outcomes, step3, frozen
TEST = benchmarks.load_test()
OWN = {it["id"] for it in TEST if it["id"].startswith("G02-")}
print(len(TEST), "test questions from", cands[0].name, "| written by our group:", sorted(OWN))
"""),
    md("## 3 · Freeze the configuration (once, before any test run)"),
    code("""FROZEN = OUT / "frozen.json"
if FROZEN.exists():
    params = frozen.load(FROZEN)
    print("frozen configuration already exists, not refitting")
else:
    train = step3.load_rows([str(WORK / "step3" / f"run{i}") for i in (1, 2, 3)], benches=("dev", "original"))
    params = frozen.freeze(train)
    params["frozen_at"] = datetime.datetime.now().isoformat(timespec="seconds")
    params["code"] = "main@588c81f (13 Dec 2026)"
sha = frozen.save(params, FROZEN) if not FROZEN.exists() else __import__("hashlib").sha256(FROZEN.read_text().encode()).hexdigest()
print("method:", params["label"]); print("tau:", params["tau"]); print("trained on:", params["trained_on"])
print("SHA-256 of frozen.json:", sha)
"""),
    md("## 4 · Phase A: test runs (resume-safe)"),
    code("""N_RUNS = 3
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
    md("## 5 · Phase A: self-check (part of our mechanism; sees question and answer only)"),
    code("""def check(question, answer):
    # same call as on the dev runs (max_tokens=200); retry once with more room only if the reply was cut off
    for mt in (200, 400):
        try:
            return rag.llm.complete_json(system=outcomes.SELFCHECK_SYSTEM, user=f"Question: {question}\\nSystem answer: {answer}",
                schema=outcomes.SELFCHECK_SCHEMA, model=config.AGENT_MODEL_UTILITY, max_tokens=mt)
        except json.JSONDecodeError as e:
            print("  cut-off reply, retrying with max_tokens=400")
            last = e
    raise last

for r in range(1, N_RUNS + 1):
    bdir = OUT / f"run{r}" / "test"
    traces = {p.stem: json.loads(p.read_text()) for p in (bdir / "traces").glob("*.json")}
    fp = bdir / "selfcheck.json"
    cache = json.loads(fp.read_text()) if fp.exists() else {}
    res = outcomes.selfcheck_run(TEST, traces, check, cache)
    fp.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print(f"run{r}: {len(traces)} traces, {len(res)} self-checks")
"""),
    md("## 6 · Phase A: baseline and improved outputs for submission"),
    code("""import csv, zipfile, collections
SUB = OUT / "submission"; SUB.mkdir(exist_ok=True)
rows = []
for r in range(1, N_RUNS + 1):
    bdir = OUT / f"run{r}" / "test"
    sc = json.loads((bdir / "selfcheck.json").read_text())
    for it in TEST:
        tp = bdir / "traces" / f"{it['id']}.json"
        if not tp.exists(): continue
        d = frozen.decide(params, json.loads(tp.read_text()), sc.get(it["id"]))
        b, m = d["baseline"], d["improved"]
        rows.append({"run": r, "case_id": it["id"], "question": it["question"],
                     "baseline_action": b["action"], "baseline_answer": b["answer"], "baseline_confidence": b["confidence"],
                     "improved_action": m["action"], "improved_answer": m["answer"],
                     "improved_confidence": m["confidence"], "gate": m["gate"],
                     "trace_file": f"traces/run{r}/{it['id']}.json", "own_group_question": it["id"] in OWN})
for name, sel in (("outputs_all_runs.csv", rows),):
    with open(SUB / name, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(sel)
for r in range(1, N_RUNS + 1):
    for sysname in ("baseline", "improved"):
        with open(SUB / f"{sysname}_run{r}.jsonl", "w", encoding="utf-8") as f:
            for x in rows:
                if x["run"] == r:
                    f.write(json.dumps({"case_id": x["case_id"], "final_action": x[f"{sysname}_action"],
                        "answer": x[f"{sysname}_answer"], "confidence": x[f"{sysname}_confidence"],
                        "trace_file": x["trace_file"], **({"gate": x["gate"]} if sysname == "improved" else {})},
                        ensure_ascii=False) + "\\n")
with zipfile.ZipFile(SUB / "G02_heldout_outputs_and_traces.zip", "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(SUB.glob("*.jsonl")) + [SUB / "outputs_all_runs.csv", FROZEN]:
        z.write(p, p.name)
    for r in range(1, N_RUNS + 1):
        for p in sorted((OUT / f"run{r}" / "test" / "traces").glob("*.json")):
            z.write(p, f"traces/run{r}/{p.name}")
        z.write(OUT / f"run{r}" / "test" / "selfcheck.json", f"traces/run{r}/selfcheck.json")
cnt = collections.Counter((x["baseline_action"], x["improved_action"]) for x in rows)
print("rows:", len(rows), "(expected", 43 * N_RUNS, ")")
for (b, m), n in sorted(cnt.items()): print(f"  baseline {b:8s} -> improved {m:8s}: {n}")
print("submission package:", SUB / "G02_heldout_outputs_and_traces.zip")
"""),
    md("""## 7 · Phase B (from 21 Dec): evaluation with the released labels
Put the released file (reference answers and expected actions) into `My Drive/AdvGenAI/step3_test/labels/`, then run the cells below. The frozen configuration is used as is."""),
    code("""LABELS = sorted([p for p in (OUT / "labels").glob("*") if p.suffix in (".jsonl", ".csv", ".xlsx")]) if (OUT / "labels").exists() else []
assert LABELS, f"Put the labels file into {OUT / 'labels'} first (released 21 Dec)."
os.environ["G02_TEST"] = str(LABELS[0])
TESTL = benchmarks.load_test()
assert all(it["acceptable"] for it in TESTL), "labels file has no expected actions"
print(len(TESTL), "labelled test questions;", collections.Counter(it["expected"] for it in TESTL))

def grade(question, gold, candidate):
    return rag.llm.complete_json(system=outcomes.JUDGE_SYSTEM, user=f"Question: {question}\\nGold answer: {gold}\\nCandidate answer: {candidate}",
        schema=outcomes.JUDGE_SCHEMA, model=config.AGENT_MODEL_UTILITY, max_tokens=300)
for r in range(1, N_RUNS + 1):
    bdir = OUT / f"run{r}" / "test"
    traces = {p.stem: json.loads(p.read_text()) for p in (bdir / "traces").glob("*.json")}
    fp = bdir / "judgments.json"
    cache = json.loads(fp.read_text()) if fp.exists() else {}
    res = outcomes.judge_run(TESTL, traces, grade, cache)
    fp.write_text(json.dumps(res, indent=1, ensure_ascii=False)); print(f"run{r}: {len(res)} graded")
"""),
    code("""from IPython.display import Markdown, display
train = step3.load_rows([str(WORK / "step3" / f"run{i}") for i in (1, 2, 3)], benches=("dev", "original"))
test = step3.load_rows([str(OUT / f"run{i}") for i in range(1, N_RUNS + 1)], benches=("test",))
# the evaluation refits deterministically from the same training rows; check it equals the frozen gate
assert abs(frozen.freeze(train)["tau"] - params["tau"]) < 1e-12, "evaluation would not use the frozen threshold"
RES = OUT / "results"; RES.mkdir(exist_ok=True)
parts = []
for label, rows_ in (("all 43 questions", test), ("without our own questions (G02-*)", [r for r in test if r["item"]["id"] not in OWN])):
    for cost in (0.0, 1.0):
        res = step3.heldout(train, rows_, cost=cost)
        parts.append(f"## Held-out test · {label} · wrong answer costs {cost:g}\\n\\n" + step3.to_markdown(res, step3.run_agreement(rows_)))
        (RES / f"heldout_{'all' if rows_ is test else 'noown'}_cost{cost:g}.json").write_text(json.dumps(res, indent=1))
text = "\\n\\n---\\n\\n".join(parts)
(RES / "heldout_results.md").write_text(text)
display(Markdown(text))
"""),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"name": "python3", "display_name": "Python 3"},
                                    "language_info": {"name": "python"}, "colab": {"provenance": []},
                                    "accelerator": "GPU"}, "nbformat": 4, "nbformat_minor": 5}
(ROOT / "notebooks" / "03_heldout_test.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False))
print("written notebooks/03_heldout_test.ipynb", len(cells), "cells")
