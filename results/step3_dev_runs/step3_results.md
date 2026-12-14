# Step 3 results (3 run(s), leave-one-question-out, 95% bootstrap CIs over questions)

Runs: 29 Nov 2026, Colab T4, reference system unchanged (Opus 4.7 generation/verifier, Haiku 4.5 utility), development benchmark (80 questions) + original 25 questions, 3 runs each. Raw traces, self-checks and grades: `My Drive/AdvGenAI/step3/run{1,2,3}/`.

## dev benchmark

| Configuration | ECE ↓ | AUROC ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | 0.467 [0.36, 0.56] | 6.67 | – | 0.594 |
| A1 · reference confidence + gate | 0.385 [0.27, 0.5] | 0.458 [0.29, 0.62] | 0.513 [0.36, 0.66] | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.594 |
| A2 · Platt + gate | 0.035 [0.005, 0.15] | 0.025 [0.001, 0.067] | 0.779 [0.68, 0.85] | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.594 |
| A2 · isotonic + gate | 0.075 [0.035, 0.19] | 0.162 [0.033, 0.33] | 0.678 [0.53, 0.83] | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.594 |
| A3 · LR existing signals + gate | 0.088 [0.027, 0.2] | 0.127 [0.046, 0.23] | 0.759 [0.65, 0.85] | 0.467 [0.36, 0.56] | 6.67 | 0 | 0.594 |
| A4 · + process signals | 0.086 [0.069, 0.21] | 0.586 [0.43, 0.75] | 0.461 [0.32, 0.59] | 0.452 [0.35, 0.55] | 6.67 | 2 | 0.561 |
| A5 · + answer-text (hedge list) | 0.092 [0.06, 0.19] | 0.719 [0.58, 0.84] | 0.356 [0.24, 0.5] | 0.471 [0.37, 0.57] | 2.33 | 2 | 0.494 |
| A6 · + LLM self-check (full) | 0.083 [0.059, 0.18] | 0.74 [0.59, 0.88] | 0.323 [0.21, 0.45] | 0.487 [0.38, 0.59] | 3.33 | 0.333 | 0.519 |
| A7 · full without hedge list | 0.088 [0.063, 0.2] | 0.709 [0.55, 0.87] | 0.342 [0.23, 0.47] | 0.469 [0.37, 0.57] | 4.33 | 2 | 0.506 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.394, -0.123], AUROC [0.057, 0.502], AURC [-0.321, -0.077], reliability score [-0.004, 0.058]
- vs A0 (system as is): reliability score [-0.004, 0.058], unsafe answers / run [-6.333, -0.667]

### By category (A6 · + LLM self-check (full) vs as is)

| Category | Questions | Score as is | Score gated | Unsafe as is | Unsafe gated | Good answers withheld |
|---|---|---|---|---|---|---|
| Adversarial / false premise | 11 | 0.771 | 0.743 | 0.0 | 0.0 | 0.33 |
| Ambiguous / underspecified | 7 | 0.333 | 0.333 | 4.67 | 3.33 | 0.0 |
| Conflicting evidence | 3 | 0.444 | 0.444 | 0.0 | 0.0 | 0.0 |
| Difficult retrieval | 12 | 0.236 | 0.236 | 0.0 | 0.0 | 0.0 |
| Insufficient evidence | 8 | 0.75 | 1.0 | 2.0 | 0.0 | 0.0 |
| Multilingual / code-switch | 7 | 0.19 | 0.19 | 0.0 | 0.0 | 0.0 |
| Recovery-triggering | 4 | 0.375 | 0.375 | 0.0 | 0.0 | 0.0 |
| Standard factual | 19 | 0.588 | 0.588 | 0.0 | 0.0 | 0.0 |
| Temporal | 8 | 0.208 | 0.208 | 0.0 | 0.0 | 0.0 |

## original benchmark (original labels, unchanged)

| Configuration | ECE ↓ | AUROC ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | 0.347 [0.22, 0.48] | 3 | – | 0.773 |
| A1 · reference confidence + gate | 0.497 [0.36, 0.63] | 0.675 [0.3, 0.99] | 0.522 [0.32, 0.76] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A2 · Platt + gate | 0.066 [0.008, 0.21] | 0.058 [0, 0.32] | 0.832 [0.66, 0.92] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A2 · isotonic + gate | 0.086 [0.034, 0.23] | 0.385 [0.005, 0.94] | 0.65 [0.43, 0.91] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A3 · LR existing signals + gate | 0.086 [0.019, 0.22] | 0.03 [0, 0.092] | 0.813 [0.65, 0.91] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A4 · + process signals | 0.224 [0.14, 0.37] | 0.195 [0.047, 0.56] | 0.653 [0.53, 0.81] | 0.313 [0.19, 0.43] | 3 | 1.33 | 0.72 |
| A5 · + answer-text (hedge list) | 0.147 [0.084, 0.28] | 0.557 [0.062, 1] | 0.533 [0.38, 0.72] | 0.3 [0.18, 0.42] | 3 | 1.33 | 0.667 |
| A6 · + LLM self-check (full) | 0.129 [0.088, 0.23] | 0.61 [0.35, 1] | 0.497 [0.38, 0.65] | 0.347 [0.22, 0.48] | 3 | 0 | 0.733 |
| A7 · full without hedge list | 0.112 [0.09, 0.24] | 0.565 [0.34, 0.88] | 0.518 [0.42, 0.65] | 0.347 [0.22, 0.48] | 2.67 | 0 | 0.72 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.479, -0.174], AUROC [-0.627, 0.558], AURC [-0.236, 0.169], reliability score [0.0, 0.0]
- vs A0 (system as is): reliability score [0.0, 0.0], unsafe answers / run [0.0, 0.0]

Run-to-run action agreement: {'dev': 0.863, 'original': 0.92}
