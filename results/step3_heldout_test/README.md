# Held-out test: baseline and improved outputs (Phase A)

These are the outputs submitted to the course instructor on 17 Dec 2026. The test set has 43 questions (`Test_Execution_ONLY_v1.0.csv`), and each was run 3 times. This folder holds the baseline and improved outputs together with their decision traces. They were produced with [`notebooks/03_heldout_test.ipynb`](../../notebooks/03_heldout_test.ipynb).

## What is here

The files below are the contents of `G02_heldout_outputs_and_traces.zip`, the package sent to the instructor (SHA-256 starts `c8f027a4babbb937`), unpacked.

| File | Content |
|---|---|
| `baseline_run{1,2,3}.jsonl` | Baseline system: final action, answer, confidence and trace file per `case_id` |
| `improved_run{1,2,3}.jsonl` | Improved system (calibrator + abstention gate): the same fields plus the gate decision |
| `outputs_all_runs.csv` | Both systems side by side, 129 rows (43 questions × 3 runs) |
| `traces/run{1,2,3}/<case_id>.json` | Full decision trace for each question and run |
| `traces/run{1,2,3}/selfcheck.json` | Self-check output used by the calibrator (sees question and answer only) |
| `frozen.json` | Frozen configuration of the improvement |

## How it was produced

- **Frozen before testing.** `frozen.json` was fitted once on the development runs, before any test question was run, and was not changed afterwards. It contains the calibrator coefficients and the abstention threshold τ = 0.125. Its SHA-256 is `96adc84f43cd0d81ae5bb75cbc23213c68092be5096677e4b535a837078fa28c`.
- **Same runs for both systems.** Both systems use the same agent runs and traces. The improved system only applies the calibrator and the gate to the baseline trace, so any difference between the two comes from the mechanism alone.
- **No tuning on the test set.** Nothing was fitted or tuned on the test questions.
- **Own questions.** G02-003, G02-004 and G02-010 were written by our group and are marked `own_group_question` in the CSV. In Phase B, results are reported both with and without them.
- **Implementation note.** In one case the self-check step stopped on a reply it could not parse. We added a single retry with a larger output limit (same prompt, schema and model) and reran the step. On the rerun every reply parsed normally.

## What the gate did

| | Run 1 | Run 2 | Run 3 | Total |
|---|---|---|---|---|
| Answer kept | 26 | 27 | 25 | 78 |
| Answer withheld by the gate | 3 | 4 | 4 | 11 |
| Abstain (unchanged) | 12 | 10 | 12 | 34 |
| Clarify (unchanged) | 2 | 2 | 2 | 6 |

## Phase B (22 Dec): evaluation with the released labels

Run with [`notebooks/03b_heldout_phaseB_light.ipynb`](../../notebooks/03b_heldout_phaseB_light.ipynb) on exactly the outputs above. The notebook checks that `frozen.json` is the submitted file (SHA-256) and that refitting on the 314 development rows gives the frozen τ = 0.125. It then grades the 76 answers that need grading with the same LLM judge as the development runs, and evaluates once.

- **Results:** [`heldout_results.md`](heldout_results.md), with all 43 questions and without our own 3, each for wrong-answer cost 0 and 1. The machine-readable versions are `heldout_*_cost*.json`.
- **Not in the repo:** the instructor's labels file (`Test_Benchmark_PRIVATE_v1.0`), which must not be shared with other groups; the judge's per-answer reasons, which can repeat the reference answers; and the per-category tables, which together with the public test questions would hint at the labels. All three are kept in Drive.
