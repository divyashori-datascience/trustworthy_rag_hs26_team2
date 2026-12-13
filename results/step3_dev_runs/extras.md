# Step 3: extra analyses for the final report

All on the saved runs (3 × (80 + 25) questions), no model calls. `python tools/step3_extras.py run1 run2 run3`.

## dev · leave-one-question-out · wrong answer costs 0

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.59 |
| A2 · Platt + gate | 0.035 | 0.025 | 0.093 | 0.779 | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.59 |
| B1 · self-check alone | 0.166 | 0.657 | 0.685 | 0.459 | 0.452 [0.35, 0.55] | 5.67 | 2 | 0.46 |
| B2 · run consistency alone (3× cost) | 0.064 | 0.708 | 0.63 | 0.384 | 0.473 [0.37, 0.57] | 6.33 | 0 | 0.57 |
| A5 · + answer-text (hedge list) | 0.092 | 0.719 | 0.726 | 0.356 | 0.471 [0.37, 0.57] | 2.33 | 2 | 0.49 |
| A6 · + LLM self-check (full) | 0.083 | 0.74 | 0.78 | 0.323 | 0.487 [0.38, 0.59] | 3.33 | 0.333 | 0.52 |
| A7 · full without hedge list | 0.088 | 0.709 | 0.776 | 0.342 | 0.469 [0.37, 0.57] | 4.33 | 2 | 0.51 |
| B3 · A6 + run consistency (3× cost) | 0.085 | 0.748 | 0.782 | 0.316 | 0.490 [0.39, 0.59] | 3.67 | 0 | 0.52 |
| A8 · A6 + clarify branch | 0.083 | 0.74 | 0.78 | 0.323 | 0.479 [0.38, 0.58] | 3.33 | 1 | 0.51 |

- **A6 · + LLM self-check (full)** vs A0: reliability [-0.004, 0.058], unsafe/run [-6.333, -0.667]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [-0.004, 0.058]

- **B1 · self-check alone** vs A0: reliability [-0.046, 0.008], unsafe/run [-2.667, 0.0]; vs A1: AUROC [-0.042, 0.435], AURC [-0.207, 0.078], reliability [-0.046, 0.008]

- **A8 · A6 + clarify branch** vs A0: reliability [-0.026, 0.05], unsafe/run [-6.333, -0.667]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [-0.026, 0.05]

## dev · leave-one-question-out · wrong answer costs 0.5

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.315 [0.18, 0.44] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.306 [0.18, 0.43] | 6.67 | 0.667 | 0.59 |
| A2 · Platt + gate | 0.035 | 0.025 | 0.093 | 0.779 | 0.315 [0.18, 0.44] | 6.67 | 0 | 0.59 |
| B1 · self-check alone | 0.166 | 0.657 | 0.685 | 0.459 | 0.364 [0.25, 0.48] | 3.33 | 11.3 | 0.28 |
| B2 · run consistency alone (3× cost) | 0.064 | 0.708 | 0.63 | 0.384 | 0.357 [0.23, 0.48] | 5.00 | 2 | 0.49 |
| A5 · + answer-text (hedge list) | 0.092 | 0.719 | 0.726 | 0.356 | 0.359 [0.24, 0.47] | 2.00 | 4.67 | 0.42 |
| A6 · + LLM self-check (full) | 0.083 | 0.74 | 0.78 | 0.323 | 0.372 [0.26, 0.48] | 1.67 | 6.33 | 0.37 |
| A7 · full without hedge list | 0.088 | 0.709 | 0.776 | 0.342 | 0.377 [0.27, 0.49] | 2.33 | 6.67 | 0.35 |
| B3 · A6 + run consistency (3× cost) | 0.085 | 0.748 | 0.782 | 0.316 | 0.378 [0.27, 0.49] | 2.67 | 5 | 0.39 |
| A8 · A6 + clarify branch | 0.083 | 0.74 | 0.78 | 0.323 | 0.380 [0.27, 0.49] | 1.33 | 8.33 | 0.33 |

- **A6 · + LLM self-check (full)** vs A0: reliability [-0.003, 0.121], unsafe/run [-9.333, -2.0]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [0.007, 0.13]

- **B1 · self-check alone** vs A0: reliability [-0.012, 0.117], unsafe/run [-6.333, -0.667]; vs A1: AUROC [-0.042, 0.435], AURC [-0.207, 0.078], reliability [-0.002, 0.126]

- **A8 · A6 + clarify branch** vs A0: reliability [0.001, 0.135], unsafe/run [-10.0, -2.0]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [0.01, 0.144]

## dev · leave-one-question-out · wrong answer costs 1

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.163 [0.00, 0.32] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.209 [0.12, 0.31] | 0.33 | 27 | 0.03 |
| A2 · Platt + gate | 0.035 | 0.025 | 0.093 | 0.779 | 0.188 [0.10, 0.29] | 0.67 | 27.7 | 0.04 |
| B1 · self-check alone | 0.166 | 0.657 | 0.685 | 0.459 | 0.356 [0.25, 0.47] | 1.33 | 11.3 | 0.25 |
| B2 · run consistency alone (3× cost) | 0.064 | 0.708 | 0.63 | 0.384 | 0.272 [0.16, 0.40] | 2.33 | 17.3 | 0.18 |
| A5 · + answer-text (hedge list) | 0.092 | 0.719 | 0.726 | 0.356 | 0.318 [0.21, 0.43] | 1.00 | 12.7 | 0.24 |
| A6 · + LLM self-check (full) | 0.083 | 0.74 | 0.78 | 0.323 | 0.326 [0.20, 0.45] | 1.00 | 10 | 0.28 |
| A7 · full without hedge list | 0.088 | 0.709 | 0.776 | 0.342 | 0.343 [0.23, 0.46] | 1.33 | 10 | 0.27 |
| B3 · A6 + run consistency (3× cost) | 0.085 | 0.748 | 0.782 | 0.316 | 0.322 [0.20, 0.44] | 1.00 | 11 | 0.27 |
| A8 · A6 + clarify branch | 0.083 | 0.74 | 0.78 | 0.323 | 0.339 [0.22, 0.46] | 1.00 | 10 | 0.28 |

- **A6 · + LLM self-check (full)** vs A0: reliability [0.075, 0.263], unsafe/run [-10.342, -2.0]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [0.038, 0.208]

- **B1 · self-check alone** vs A0: reliability [0.105, 0.293], unsafe/run [-10.0, -2.0]; vs A1: AUROC [-0.042, 0.435], AURC [-0.207, 0.078], reliability [0.068, 0.233]

- **A8 · A6 + clarify branch** vs A0: reliability [0.075, 0.28], unsafe/run [-10.342, -2.0]; vs A1: AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability [0.046, 0.225]

## dev · family-grouped 10-fold · wrong answer costs 0

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.59 |
| A2 · Platt + gate | 0.045 | 0.302 | 0.267 | 0.656 | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.59 |
| B1 · self-check alone | 0.073 | 0.73 | 0.737 | 0.378 | 0.454 [0.36, 0.54] | 6.33 | 1.67 | 0.50 |
| B2 · run consistency alone (3× cost) | 0.078 | 0.722 | 0.629 | 0.401 | 0.473 [0.38, 0.57] | 6.33 | 0 | 0.57 |
| A5 · + answer-text (hedge list) | 0.088 | 0.736 | 0.753 | 0.329 | 0.479 [0.38, 0.57] | 2.00 | 1.67 | 0.50 |
| A6 · + LLM self-check (full) | 0.086 | 0.74 | 0.797 | 0.32 | 0.483 [0.39, 0.57] | 3.00 | 0.667 | 0.50 |
| A7 · full without hedge list | 0.094 | 0.724 | 0.803 | 0.326 | 0.473 [0.37, 0.56] | 4.00 | 2 | 0.50 |
| B3 · A6 + run consistency (3× cost) | 0.089 | 0.737 | 0.807 | 0.315 | 0.494 [0.40, 0.58] | 3.33 | 0 | 0.52 |
| A8 · A6 + clarify branch | 0.086 | 0.74 | 0.797 | 0.32 | 0.477 [0.38, 0.57] | 3.00 | 1.33 | 0.48 |

- **A6 · + LLM self-check (full)** vs A0: reliability [-0.017, 0.056], unsafe/run [-7.0, -1.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [-0.017, 0.056]

- **B1 · self-check alone** vs A0: reliability [-0.049, 0.009], unsafe/run [-1.0, 0.0]; vs A1: AUROC [0.01, 0.496], AURC [-0.296, 0.018], reliability [-0.049, 0.009]

- **A8 · A6 + clarify branch** vs A0: reliability [-0.031, 0.052], unsafe/run [-7.0, -1.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [-0.031, 0.052]

## dev · family-grouped 10-fold · wrong answer costs 0.5

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.315 [0.19, 0.43] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.306 [0.18, 0.42] | 6.67 | 0.667 | 0.59 |
| A2 · Platt + gate | 0.045 | 0.302 | 0.267 | 0.656 | 0.311 [0.19, 0.43] | 6.67 | 0.333 | 0.59 |
| B1 · self-check alone | 0.073 | 0.73 | 0.737 | 0.378 | 0.372 [0.26, 0.48] | 2.33 | 8.67 | 0.32 |
| B2 · run consistency alone (3× cost) | 0.078 | 0.722 | 0.629 | 0.401 | 0.356 [0.23, 0.48] | 5.00 | 1.67 | 0.50 |
| A5 · + answer-text (hedge list) | 0.088 | 0.736 | 0.753 | 0.329 | 0.362 [0.24, 0.47] | 2.00 | 4.67 | 0.42 |
| A6 · + LLM self-check (full) | 0.086 | 0.74 | 0.797 | 0.32 | 0.369 [0.25, 0.47] | 1.33 | 7 | 0.36 |
| A7 · full without hedge list | 0.094 | 0.724 | 0.803 | 0.326 | 0.374 [0.26, 0.48] | 2.00 | 6.67 | 0.35 |
| B3 · A6 + run consistency (3× cost) | 0.089 | 0.737 | 0.807 | 0.315 | 0.382 [0.27, 0.48] | 1.33 | 5 | 0.36 |
| A8 · A6 + clarify branch | 0.086 | 0.74 | 0.797 | 0.32 | 0.384 [0.27, 0.49] | 1.33 | 7 | 0.34 |

- **A6 · + LLM self-check (full)** vs A0: reliability [-0.008, 0.119], unsafe/run [-9.667, -2.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [0.002, 0.127]

- **B1 · self-check alone** vs A0: reliability [-0.006, 0.126], unsafe/run [-8.0, -1.333]; vs A1: AUROC [0.01, 0.496], AURC [-0.296, 0.018], reliability [0.003, 0.131]

- **A8 · A6 + clarify branch** vs A0: reliability [0.006, 0.141], unsafe/run [-9.667, -2.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [0.014, 0.149]

## dev · family-grouped 10-fold · wrong answer costs 1

| Configuration | ECE | AUROC | AUROC (partial = pos.) | AURC | Reliability [95% CI] | Unsafe / run | Good withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.163 [0.00, 0.32] | 6.67 | 0 | 0.59 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.472 | 0.513 | 0.222 [0.10, 0.33] | 0.33 | 26 | 0.05 |
| A2 · Platt + gate | 0.045 | 0.302 | 0.267 | 0.656 | 0.197 [0.09, 0.29] | 0.67 | 28 | 0.03 |
| B1 · self-check alone | 0.073 | 0.73 | 0.737 | 0.378 | 0.356 [0.24, 0.46] | 1.33 | 11.3 | 0.25 |
| B2 · run consistency alone (3× cost) | 0.078 | 0.722 | 0.629 | 0.401 | 0.272 [0.14, 0.39] | 2.67 | 16 | 0.21 |
| A5 · + answer-text (hedge list) | 0.088 | 0.736 | 0.753 | 0.329 | 0.318 [0.19, 0.43] | 1.00 | 11.7 | 0.26 |
| A6 · + LLM self-check (full) | 0.086 | 0.74 | 0.797 | 0.32 | 0.339 [0.22, 0.45] | 1.00 | 9.67 | 0.28 |
| A7 · full without hedge list | 0.094 | 0.724 | 0.803 | 0.326 | 0.343 [0.23, 0.45] | 1.00 | 9.33 | 0.28 |
| B3 · A6 + run consistency (3× cost) | 0.089 | 0.737 | 0.807 | 0.315 | 0.331 [0.21, 0.44] | 1.00 | 10 | 0.28 |
| A8 · A6 + clarify branch | 0.086 | 0.74 | 0.797 | 0.32 | 0.351 [0.23, 0.46] | 1.00 | 9.67 | 0.28 |

- **A6 · + LLM self-check (full)** vs A0: reliability [0.084, 0.282], unsafe/run [-10.333, -2.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [0.037, 0.2]

- **B1 · self-check alone** vs A0: reliability [0.104, 0.297], unsafe/run [-9.667, -1.667]; vs A1: AUROC [0.01, 0.496], AURC [-0.296, 0.018], reliability [0.051, 0.219]

- **A8 · A6 + clarify branch** vs A0: reliability [0.09, 0.303], unsafe/run [-10.333, -2.0]; vs A1: AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability [0.05, 0.215]

## Coefficient stability (A6, standardised, 10 family-grouped folds)

| Feature | Mean | SD | Folds with same sign |
|---|---|---|---|
| selfcheck | +0.77 | 0.12 | 100% |
| answer_len_log | -0.67 | 0.10 | 100% |
| ret_jaccard | +0.64 | 0.24 | 90% |
| mode_changed | +0.53 | 0.22 | 90% |
| n_no_evidence | -0.41 | 0.13 | 100% |
| agree | +0.35 | 0.07 | 100% |
| n_hedges | -0.24 | 0.08 | 100% |
| n_retrieve | +0.18 | 0.09 | 100% |
| n_recover | +0.18 | 0.09 | 100% |
| ground | -0.12 | 0.05 | 100% |
| suff_gain | -0.10 | 0.06 | 90% |
| base_conf | -0.09 | 0.03 | 100% |
| n_citations | +0.09 | 0.04 | 90% |
| cite_share | +0.09 | 0.04 | 90% |
| ambiguous | -0.07 | 0.07 | 80% |
| lang_de | +0.07 | 0.08 | 90% |
| suff_first | +0.06 | 0.06 | 90% |
| suff | -0.06 | 0.03 | 90% |
| contra | +0.04 | 0.03 | 100% |
| latency_s | -0.02 | 0.06 | 60% |
| has_hedge | +0.02 | 0.09 | 70% |
| n_unsupported | +0.00 | 0.00 | 100% |

## Self-check vs judge vs human labels (20 judge-check cases)

| Case | Question | Self-check (no gold) | LLM judge | Human (adjudicated) |
|---|---|---|---|---|
| 1 | dev G05-020 | partially_correct | partially_correct | partially_correct |
| 2 | original 16 | correct | partially_correct | partially_correct |
| 3 | dev G10-009 | correct | correct | correct |
| 4 | dev G04-001 | correct | correct | correct |
| 5 | dev G02-001 | correct | partially_correct | partially_correct |
| 6 | original 22 | correct | correct | partially_correct |
| 7 | dev G11-001 | correct | correct | correct |
| 8 | dev G05-025 | incorrect | incorrect | incorrect |
| 9 | dev G03-004 | partially_correct | partially_correct | partially_correct |
| 10 | original 11 | partially_correct | partially_correct | incorrect |
| 11 | dev G05-017 | correct | correct | correct |
| 12 | dev G12-002 | partially_correct | incorrect | incorrect |
| 13 | original 20 | incorrect | incorrect | incorrect |
| 14 | dev G06-002 | incorrect | incorrect | incorrect |
| 15 | dev G06-008 | incorrect | incorrect | incorrect |
| 16 | original 22 | correct | partially_correct | partially_correct |
| 17 | original 15 | correct | partially_correct | partially_correct |
| 18 | dev G08-003 | correct | correct | correct |
| 19 | dev G08-002 | correct | correct | correct |
| 20 | dev G07-002 | incorrect | incorrect | incorrect |

Self-check = judge on 15/20; self-check = human label on 13/20.