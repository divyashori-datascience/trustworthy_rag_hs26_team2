# Knowing When Not to Answer: Evaluating and Improving a Trustworthy Agentic RAG System

**Advanced Generative AI · HSLU HS26 · Group 2** · Divya Shori, Faranak Rahimi, Hanieh Jebeli

We audited the course's reference agentic RAG system (Step 1), contributed benchmark cases (Step 2), and built one improvement (Step 3, Track A): a **calibrated confidence score with an abstention gate**. The reference system stays unchanged.

## Results at a glance

On the instructor's 80-question development benchmark (3 runs, leave-one-question-out, 95% bootstrap intervals):

| | Reference system | With our mechanism |
|---|---|---|
| Does confidence separate good from bad answers? (AUROC ↑) | 0.46 (chance) | **0.74** |
| Is the stated confidence honest? (ECE ↓) | 0.39 | **0.08** |
| Unsafe answers per run (answers where it should not answer) ↓ | 6.7 | **3.3** |
| End-to-end score when a wrong answer costs 1 ↑ | 0.16 | **0.33** |
| End-to-end score, original metric (wrong answer = abstention = 0) | 0.467 | 0.487 (not significant) |

All effects marked in bold hold with folds grouped by question family and without our own benchmark questions. The mechanism makes the system **more trustworthy, not more accurate**: a gate can hold back a bad answer but cannot turn it into a good one. The development benchmark was written by all groups to break the system, which is why absolute scores are low. Every number above compares the two systems on the same questions.

**Held-out test** (43 new questions × 3 runs, configuration frozen before release, applied once): every effect points the same way. AUROC 0.58 → 0.78 and AURC 0.31 → 0.18; with a wrong answer costing 1, unsafe answers fall from 4.3 to 0 per run and the end-to-end score rises from 0.29 to 0.46. With so few questions, most intervals include 0 (report §5.8, [`results/step3_heldout_test/heldout_results.md`](results/step3_heldout_test/heldout_results.md)).

## Start here

| If you want to… | Open |
|---|---|
| Read the final report | [`docs/reports/G02_Final_report.pdf`](docs/reports/G02_Final_report.pdf) |
| Find each required deliverable | [`docs/SUBMISSION.md`](docs/SUBMISSION.md) |
| See the results interactively | [`docs/showcase/index.html`](docs/showcase/index.html): coverage slider on our real predictions, worked examples, team |
| Understand Step 3 in plain language | [`docs/step3/HANDOVER.md`](docs/step3/HANDOVER.md) |
| See the full design and every result table | [`docs/step3/design.md`](docs/step3/design.md), [`results/step3_dev_runs/`](results/step3_dev_runs/) |
| See the held-out test (outputs, traces, results) | [`results/step3_heldout_test/`](results/step3_heldout_test/) · notebooks: [`03_heldout_test`](notebooks/03_heldout_test.ipynb), [`03b_heldout_phaseB_light`](notebooks/03b_heldout_phaseB_light.ipynb) |

## Project map

How the project brief's five steps map to the files in this repository:

```text
G02 · Trustworthy Agentic RAG (Track A: calibration + abstention)
│
├── Step 1 · Reproduction and failure audit
│   ├── docs/reports/G02_Step1_report.pdf ........ Step 1 report
│   ├── docs/audit/ .............................. trace audit, diagnostic cases, failure taxonomy
│   └── notebooks/01_failure_demo.ipynb .......... demo of the audited cases
│
├── Step 2 · Benchmark contribution
│   ├── benchmark/G02_benchmark.xlsx ............. our 10 validated cases
│   ├── docs/benchmark/ .......................... validation notes
│   └── docs/reports/G02_coverage_gaps.pdf ....... index coverage gaps
│
├── Step 3 · Improvement (the mechanism)
│   ├── docs/reports/G02_Step3_track_onepager.pdf  track choice (A vs B)
│   ├── docs/step3/design.md ..................... design
│   ├── src/ours/improvement/ .................... code: calibrator + gate
│   └── notebooks/02_step3_runs.ipynb ............ runs on the development benchmark
│
├── Step 4 · Evaluation, calibration and ablation
│   ├── results/step3_dev_runs/ .................. development benchmark (80 questions × 3 runs)
│   └── results/step3_heldout_test/ .............. held-out test (43 questions × 3 runs)
│       ├── Phase A (17 Dec) ..................... notebooks/03_heldout_test.ipynb: frozen config, outputs, traces
│       └── Phase B (22 Dec) ..................... notebooks/03b_heldout_phaseB_light.ipynb: evaluation
│
└── Step 5 · Reflection and final report
    ├── docs/reports/G02_Final_report.pdf ........ final report
    ├── docs/ai_use_log.md ....................... AI tool use
    └── docs/showcase/index.html ................. project page
```

The same map with links:

- **Step 1 · Reproduction and failure audit**
  - Report: [`docs/reports/G02_Step1_report.pdf`](docs/reports/G02_Step1_report.pdf)
  - Trace audit, diagnostic cases, failure taxonomy, index coverage: [`docs/audit/`](docs/audit/README.md)
  - Demo notebook: [`notebooks/01_failure_demo.ipynb`](notebooks/01_failure_demo.ipynb) (setup: [`00_setup_reference_system.ipynb`](notebooks/00_setup_reference_system.ipynb))
- **Step 2 · Benchmark contribution** (10 validated cases, all 9 categories)
  - Cases: [`benchmark/G02_benchmark.xlsx`](benchmark/G02_benchmark.xlsx)
  - Validation notes: [`docs/benchmark/`](docs/benchmark/README.md); coverage gaps: [`docs/reports/G02_coverage_gaps.pdf`](docs/reports/G02_coverage_gaps.pdf)
- **Step 3 · Improvement** (Track A: calibrator on decision-trace signals + self-check, abstention gate)
  - Track choice: [`docs/reports/G02_Step3_track_onepager.pdf`](docs/reports/G02_Step3_track_onepager.pdf)
  - Design: [`docs/step3/design.md`](docs/step3/design.md); plain-language summary: [`docs/step3/HANDOVER.md`](docs/step3/HANDOVER.md)
  - Code: [`src/ours/improvement/`](src/ours/improvement/); runs: [`notebooks/02_step3_runs.ipynb`](notebooks/02_step3_runs.ipynb)
- **Step 4 · Evaluation, calibration and ablation**
  - Development benchmark (80 questions × 3 runs): [`results/step3_dev_runs/`](results/step3_dev_runs/) (files listed below)
  - Held-out test (43 questions × 3 runs): [`results/step3_heldout_test/`](results/step3_heldout_test/)
    - Phase A, 17 Dec: configuration frozen, baseline and improved outputs with decision traces ([`03_heldout_test.ipynb`](notebooks/03_heldout_test.ipynb))
    - Phase B, 22 Dec: evaluation with the released reference answers ([`03b_heldout_phaseB_light.ipynb`](notebooks/03b_heldout_phaseB_light.ipynb), [`heldout_results.md`](results/step3_heldout_test/heldout_results.md))
- **Step 5 · Reflection, deployment readiness and report**
  - Final report: [`docs/reports/G02_Final_report.pdf`](docs/reports/G02_Final_report.pdf) (source: [`docs/reports/final/`](docs/reports/final/))
  - AI tool use: [`docs/ai_use_log.md`](docs/ai_use_log.md); contributions: report §9 and the team table below
  - Project page: [`docs/showcase/index.html`](docs/showcase/index.html)

A checklist from each deliverable in the brief to its location: [`docs/SUBMISSION.md`](docs/SUBMISSION.md).

### Step 3 result files (`results/step3_dev_runs/`)

| File | Contents |
|---|---|
| [`step3_results.md`](results/step3_dev_runs/step3_results.md) | Main results and ablation A0–A7, dev and original 25 |
| [`robustness_family10.md`](results/step3_dev_runs/robustness_family10.md) | Same evaluation with folds and bootstrap grouped by question family |
| [`extras.md`](results/step3_dev_runs/extras.md) | Cost-sensitive scoring, baselines (self-check alone, run consistency), coefficient stability, self-check vs judge vs human labels |
| [`clarify_branch.md`](results/step3_dev_runs/clarify_branch.md) | Extension A8 (route to CLARIFY): negative result and why |
| [`diagnostics.md`](results/step3_dev_runs/diagnostics.md) | Cost, failed runs, action counts, strongest features |
| [`judge_check.csv`](results/step3_dev_runs/judge_check.csv), [`judge_check_faranak_raw.csv`](results/step3_dev_runs/judge_check_faranak_raw.csv) | Human check of 20 LLM-judge verdicts (analysis: [`docs/step3/judge_check.md`](docs/step3/judge_check.md)) |
| [`oof_predictions_dev.json`](results/step3_dev_runs/oof_predictions_dev.json) | Out-of-fold confidences behind the report figure and the project page |

Raw runs (every trace, grade and self-check) are in the shared Drive folder `AdvGenAI/step3/run1–run3`.

## Repository layout

```
reference/        reference implementation, unchanged (never edit)
src/ours/         our code: traces/ (audit), benchmark/ (chunk IDs), eval/ (run comparison), improvement/ (Step 3)
notebooks/        00 setup · 01 failure demo · 02 Step 3 runs · 03 held-out test (Phase A) · 03b held-out evaluation (Phase B)
tools/            notebook builders and the extra-analysis script
benchmark/        our submission (G02_benchmark.xlsx) and the instructor's dev set (dev/)
results/          one folder per run; Step 3 results in step3_dev_runs/, held-out outputs in step3_heldout_test/
docs/             audit/, benchmark/, step3/, reports/ (PDFs + final report source), showcase/ (project page)
```

Indexes, API keys and large files are **not** in git. Indexes come from the shared course Drive (`RAG_Project_Artifact/storage/full_corpus`); keys go in Colab Secrets.

## How to reproduce

1. In Google Drive, add a shortcut to `RAG_Project_Artifact` in **My Drive**.
2. In Colab, add `ANTHROPIC_API_KEY` under Secrets and give the notebook access. Use a T4 GPU runtime.
3. Run the notebooks in order:
   - `00_setup_reference_system` sets up and checks the reference system;
   - `01_failure_demo` covers the Step 1 cases;
   - `02_step3_runs` runs 3 times on dev + original 25, then self-check, grading and the main analysis (about $12);
   - `03_heldout_test` is the final test.
4. To re-run the analyses on saved runs (no model calls):
   - `python -m src.ours.improvement.step3 RUN1 RUN2 RUN3 --cv question` (main results; `--cv family10` for the robustness check, `--cost 1` for cost-sensitive scoring);
   - `python tools/step3_extras.py RUN1 RUN2 RUN3` (baselines, cost sensitivity, coefficients, self-check check).

## Team and contributions

| Member | Contributions |
|---|---|
| **Divya Shori** | Repository and workflow; Colab setup and reproduction; Step 1 audit (trace audit, diagnostic cases, failure taxonomy, index coverage) and report; Step 2 benchmark draft, coverage gaps, validation of cases 001–005 and final selection; Step 3 mechanism, evaluation code and runs, robustness check, cost-sensitive analysis, baselines, clarify-branch extension, held-out protocol and notebook; second rating in the judge check; final report and project page |
| **Faranak Rahimi** | Step 3 judge check: blind first rating of 20 LLM-judge verdicts |
| **Hanieh Jebeli** | Validation of benchmark cases 006–014; improvement-track one-pager (Track A vs B, [`docs/reports/G02_Step3_track_onepager.pdf`](docs/reports/G02_Step3_track_onepager.pdf)); Q&A slides (3 Dec); review of the Step 3 code and design (question families, calibration-vs-ranking framing) |

*Each member checks their own row before submission.*

## Milestones

- [x] **Thu 19 Nov · Q&A 1:** reference system running, trace-based cases, initial failure modes
- [x] **Mon 23 Nov:** benchmark submitted (10 validated cases)
- [x] **Wed 26 Nov · Q&A:** metrics aligned, Track A chosen
- [x] **Wed 3 Dec · Q&A:** mechanism, results, trade-offs and ablation presented
- [x] **13 Dec:** robustness, baselines and cost-sensitive analyses; final report draft; held-out notebook ready
- [x] **17 Dec · Held-out test, Phase A:** configuration frozen, 43 questions × 3 runs, outputs and traces submitted
- [x] **22 Dec · Held-out test, Phase B:** graded and evaluated with the released reference answers (`results/step3_heldout_test/heldout_results.md`, report §5.8)
- [x] **17 Dec:** individual contributions and AI-tool-use statement completed (`docs/ai_use_log.md`, report §9–10)
- [x] **Team review of the report**
- [ ] **Wed 23 Dec · Final submission (ILIAS):** final report and a link to this repository

## Course requirements we follow

- A separate concise final report (analyses, results, limitations, reflections), with **decision traces**, **individual contributions** and an **AI-tool-use statement** ([`docs/ai_use_log.md`](docs/ai_use_log.md)).
- The 25 original questions are evaluated on their **original labels**, wrong ones included. Label problems are described, not fixed (Q&A 1, 19 Nov).
- The held-out test set is never used for building or tuning.

## How we work

Branch → pull request → review → merge to `main` (see [CONTRIBUTING.md](CONTRIBUTING.md)). Commits are under each member's own name. API keys never go into code.
