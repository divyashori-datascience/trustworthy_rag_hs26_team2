# Submission map: Group 2, Advanced GenAI HS26

**Project:** Evaluating and Improving Trustworthy Agentic RAG Systems (Track A: calibrated confidence and abstention)
**Team:** Divya Shori, Faranak Rahimi, Hanieh Jebeli
**Repository:** https://github.com/divyashori-datascience/trustworthy_rag_hs26_team2
**Final report:** [`docs/reports/G02_Final_report.pdf`](reports/G02_Final_report.pdf)

This page maps each deliverable in the project brief to where it is.

## Required deliverables

| Deliverable (project brief) | Where |
|---|---|
| Codebase / notebook based on the reference system | Mechanism: [`src/ours/improvement/`](../src/ours/improvement/). Notebooks: [`00_setup_reference_system`](../notebooks/00_setup_reference_system.ipynb), [`01_failure_demo`](../notebooks/01_failure_demo.ipynb), [`02_step3_runs`](../notebooks/02_step3_runs.ipynb), [`03_heldout_test`](../notebooks/03_heldout_test.ipynb), [`03b_heldout_phaseB_light`](../notebooks/03b_heldout_phaseB_light.ipynb). Unchanged reference system: [`reference/`](../reference/) |
| Benchmark contribution (validated cases) | [`benchmark/G02_benchmark.xlsx`](../benchmark/G02_benchmark.xlsx), notes and validation in [`docs/benchmark/`](benchmark/), coverage gaps in [`docs/reports/G02_coverage_gaps.pdf`](reports/G02_coverage_gaps.pdf) |
| Evaluation results (baseline vs improved) | Development benchmark: [`results/step3_dev_runs/`](../results/step3_dev_runs/). Held-out test: [`results/step3_heldout_test/heldout_results.md`](../results/step3_heldout_test/heldout_results.md). Report §5 |
| Decision traces / logs | Held-out test, both systems, 129 traces: [`results/step3_heldout_test/traces/`](../results/step3_heldout_test/traces/). Step 1 traces: [`docs/audit/`](audit/) and [`reference/results/`](../reference/results/) |
| Final report | [`docs/reports/G02_Final_report.pdf`](reports/G02_Final_report.pdf) (source: [`docs/reports/final/`](reports/final/)) |
| System demonstration (runnable demo or reproducible examples) | [`notebooks/01_failure_demo.ipynb`](../notebooks/01_failure_demo.ipynb) (Step 1 cases); worked examples in report §6; interactive project page [`docs/showcase/index.html`](showcase/index.html); "How to reproduce" section in the [README](../README.md) |
| Individual contributions | Report §9 and the [README](../README.md) team table |
| Use of AI tools | Report §10 and [`docs/ai_use_log.md`](ai_use_log.md) |

## Step by step

| Step (points) | What the brief asks for | Where |
|---|---|---|
| 1 · Reproduction and failure audit (15) | Reproduction, trace audit, diagnostic cases, failure taxonomy | [`docs/reports/G02_Step1_report.pdf`](reports/G02_Step1_report.pdf), [`docs/audit/`](audit/), report §2 |
| 2 · Benchmark (15) | Validated cases with evidence, categories, expected actions | [`benchmark/G02_benchmark.xlsx`](../benchmark/G02_benchmark.xlsx), report §3 |
| 3 · Improvement (20) | Track, bottleneck, mechanism, expected effect, metric, trade-off, ablation; before/after examples | [`docs/reports/G02_Step3_track_onepager.pdf`](reports/G02_Step3_track_onepager.pdf), [`docs/step3/design.md`](step3/design.md), report §4 and §6 |
| 4 · Evaluation, calibration, ablation (15) | Baseline vs improved; ablation; shared benchmark; own cases; calibration and threshold analysis; qualitative examples; trade-offs; common metrics | Report §5.1 to §5.9 (ablation A0 to A8, baselines B1 to B3, operating points, cost sensitivity, judge check, held-out test with common metrics, our own benchmark cases), §6, §7 |
| 5 · Reflection and deployment (10) | Deployment reflection; Step 1 case revisited; learning reflection; limitations; future work | Report §7 and §8.1 to §8.4 |

## Held-out test

- **Phase A (17 Dec):** configuration frozen before testing (`frozen.json`, SHA-256 `96adc84f…fa28c`). Baseline and improved outputs with decision traces were submitted to the instructor: [`results/step3_heldout_test/`](../results/step3_heldout_test/).
- **Phase B (22 Dec):** evaluated once with the released reference answers, with no further tuning: report §5.8.
- **Own questions:** G02-003, G02-004 and G02-010 were written by our group, and results are reported with and without them.
- **Private labels:** the instructor's labels file is not in this repository, as requested.
