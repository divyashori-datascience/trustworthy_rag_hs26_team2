## Held-out test · all 43 questions · wrong answer costs 0

# Step 3 results (3 run(s), fitted once on dev + original, applied once to the held-out test set, 95% bootstrap CIs over test questions)

## test benchmark

| Configuration | ECE ↓ | AUROC ↑ | AUROC, partial = positive ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.554 [0.42, 0.68] | 4.33 | – | 0.69 |
| A1 · reference confidence + gate | 0.256 [0.14, 0.41] | 0.581 [0.37, 0.78] | 0.625 | 0.314 [0.15, 0.5] | 0.554 [0.42, 0.68] | 4.33 | 0 | 0.69 |
| A2 · Platt + gate | 0.148 [0.011, 0.28] | 0.419 [0.22, 0.63] | 0.375 | 0.428 [0.24, 0.64] | 0.554 [0.42, 0.68] | 4.33 | 0 | 0.69 |
| A5 · + answer-text (hedge list) | 0.215 [0.13, 0.35] | 0.632 [0.43, 0.83] | 0.793 | 0.263 [0.14, 0.4] | 0.508 [0.38, 0.64] | 2.67 | 4 | 0.504 |
| A6 · + LLM self-check (full) | 0.146 [0.1, 0.26] | 0.783 [0.63, 0.91] | 0.943 | 0.18 [0.088, 0.31] | 0.562 [0.43, 0.69] | 3.33 | 0.667 | 0.605 |
| A7 · full without hedge list | 0.16 [0.1, 0.27] | 0.784 [0.63, 0.91] | 0.907 | 0.18 [0.088, 0.32] | 0.578 [0.45, 0.7] | 2.67 | 0.667 | 0.597 |
| B1 · self-check alone | 0.156 [0.084, 0.26] | 0.826 [0.71, 0.93] | 0.878 | 0.179 [0.078, 0.35] | 0.609 [0.48, 0.74] | 1.33 | 0.667 | 0.527 |
| A8 · A6 + clarify branch | 0.146 [0.1, 0.26] | 0.783 [0.63, 0.91] | 0.943 | 0.18 [0.088, 0.31] | 0.562 [0.43, 0.69] | 3.33 | 0.667 | 0.605 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.283, 0.116], AUROC [-0.055, 0.483], AURC [-0.275, -0.002], reliability score [-0.039, 0.054]
- vs A0 (system as is): reliability score [-0.039, 0.054], unsafe answers / run [-3.0, 0.0]

**Paired differences, A8 · A6 + clarify branch vs A0** (system as is): reliability score [-0.039, 0.054], unsafe answers / run [-3.0, 0.0]


Run-to-run action agreement: {'test': 0.907}

---

## Held-out test · all 43 questions · wrong answer costs 1

# Step 3 results (3 run(s), fitted once on dev + original, applied once to the held-out test set, 95% bootstrap CIs over test questions)

**Cost-sensitive scoring:** a wrong answer costs 1.0 (answer value = y − 1.0·(1 − y)).

## test benchmark

| Configuration | ECE ↓ | AUROC ↑ | AUROC, partial = positive ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.287 [0.062, 0.49] | 4.33 | – | 0.69 |
| A1 · reference confidence + gate | 0.256 [0.14, 0.41] | 0.581 [0.37, 0.78] | 0.625 | 0.314 [0.15, 0.5] | 0.233 [0.12, 0.37] | 0 | 20.7 | 0 |
| A2 · Platt + gate | 0.148 [0.011, 0.28] | 0.419 [0.22, 0.63] | 0.375 | 0.428 [0.24, 0.64] | 0.233 [0.12, 0.37] | 0 | 20.7 | 0 |
| A5 · + answer-text (hedge list) | 0.215 [0.13, 0.35] | 0.632 [0.43, 0.83] | 0.793 | 0.263 [0.14, 0.4] | 0.349 [0.23, 0.49] | 0 | 14 | 0.163 |
| A6 · + LLM self-check (full) | 0.146 [0.1, 0.26] | 0.783 [0.63, 0.91] | 0.943 | 0.18 [0.088, 0.31] | 0.457 [0.32, 0.6] | 0 | 8.33 | 0.302 |
| A7 · full without hedge list | 0.16 [0.1, 0.27] | 0.784 [0.63, 0.91] | 0.907 | 0.18 [0.088, 0.32] | 0.403 [0.26, 0.55] | 0.667 | 10.7 | 0.264 |
| B1 · self-check alone | 0.156 [0.084, 0.26] | 0.826 [0.71, 0.93] | 0.878 | 0.179 [0.078, 0.35] | 0.442 [0.3, 0.59] | 0.667 | 10 | 0.279 |
| A8 · A6 + clarify branch | 0.146 [0.1, 0.26] | 0.783 [0.63, 0.91] | 0.943 | 0.18 [0.088, 0.31] | 0.481 [0.34, 0.62] | 0 | 8.33 | 0.302 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.283, 0.116], AUROC [-0.055, 0.483], AURC [-0.275, -0.002], reliability score [0.116, 0.341]
- vs A0 (system as is): reliability score [0.0, 0.364], unsafe answers / run [-8.333, -1.0]

**Paired differences, A8 · A6 + clarify branch vs A0** (system as is): reliability score [0.0, 0.411], unsafe answers / run [-8.333, -1.0]


Run-to-run action agreement: {'test': 0.907}

---

## Held-out test · without our own questions (G02-*) · wrong answer costs 0

# Step 3 results (3 run(s), fitted once on dev + original, applied once to the held-out test set, 95% bootstrap CIs over test questions)

## test benchmark

| Configuration | ECE ↓ | AUROC ↑ | AUROC, partial = positive ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.529 [0.39, 0.66] | 4.33 | – | 0.667 |
| A1 · reference confidence + gate | 0.285 [0.16, 0.44] | 0.555 [0.34, 0.77] | 0.611 | 0.357 [0.18, 0.54] | 0.529 [0.39, 0.66] | 4.33 | 0 | 0.667 |
| A2 · Platt + gate | 0.117 [0.009, 0.26] | 0.445 [0.23, 0.66] | 0.389 | 0.443 [0.26, 0.66] | 0.529 [0.39, 0.66] | 4.33 | 0 | 0.667 |
| A5 · + answer-text (hedge list) | 0.194 [0.12, 0.33] | 0.656 [0.46, 0.83] | 0.813 | 0.28 [0.14, 0.42] | 0.504 [0.38, 0.63] | 2.67 | 3 | 0.492 |
| A6 · + LLM self-check (full) | 0.137 [0.1, 0.26] | 0.776 [0.6, 0.92] | 0.938 | 0.208 [0.1, 0.35] | 0.537 [0.4, 0.66] | 3.33 | 0.667 | 0.575 |
| A7 · full without hedge list | 0.136 [0.086, 0.26] | 0.788 [0.63, 0.91] | 0.905 | 0.199 [0.1, 0.34] | 0.554 [0.42, 0.68] | 2.67 | 0.667 | 0.567 |
| B1 · self-check alone | 0.141 [0.074, 0.25] | 0.812 [0.67, 0.93] | 0.871 | 0.216 [0.091, 0.38] | 0.588 [0.45, 0.71] | 1.33 | 0.667 | 0.492 |
| A8 · A6 + clarify branch | 0.137 [0.1, 0.26] | 0.776 [0.6, 0.92] | 0.938 | 0.208 [0.1, 0.35] | 0.537 [0.4, 0.66] | 3.33 | 0.667 | 0.575 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.319, 0.09], AUROC [-0.067, 0.501], AURC [-0.288, -0.0], reliability score [-0.05, 0.058]
- vs A0 (system as is): reliability score [-0.05, 0.058], unsafe answers / run [-2.667, 0.0]

**Paired differences, A8 · A6 + clarify branch vs A0** (system as is): reliability score [-0.05, 0.058], unsafe answers / run [-2.667, 0.0]


Run-to-run action agreement: {'test': 0.9}

---

## Held-out test · without our own questions (G02-*) · wrong answer costs 1

# Step 3 results (3 run(s), fitted once on dev + original, applied once to the held-out test set, 95% bootstrap CIs over test questions)

**Cost-sensitive scoring:** a wrong answer costs 1.0 (answer value = y − 1.0·(1 − y)).

## test benchmark

| Configuration | ECE ↓ | AUROC ↑ | AUROC, partial = positive ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | – | 0.25 [0.017, 0.46] | 4.33 | – | 0.667 |
| A1 · reference confidence + gate | 0.285 [0.16, 0.44] | 0.555 [0.34, 0.77] | 0.611 | 0.357 [0.18, 0.54] | 0.25 [0.12, 0.38] | 0 | 17.7 | 0 |
| A2 · Platt + gate | 0.117 [0.009, 0.26] | 0.445 [0.23, 0.66] | 0.389 | 0.443 [0.26, 0.66] | 0.25 [0.12, 0.38] | 0 | 17.7 | 0 |
| A5 · + answer-text (hedge list) | 0.194 [0.12, 0.33] | 0.656 [0.46, 0.83] | 0.813 | 0.28 [0.14, 0.42] | 0.35 [0.21, 0.49] | 0 | 12 | 0.15 |
| A6 · + LLM self-check (full) | 0.137 [0.1, 0.26] | 0.776 [0.6, 0.92] | 0.938 | 0.208 [0.1, 0.35] | 0.45 [0.31, 0.59] | 0 | 7 | 0.283 |
| A7 · full without hedge list | 0.136 [0.086, 0.26] | 0.788 [0.63, 0.91] | 0.905 | 0.199 [0.1, 0.34] | 0.408 [0.26, 0.55] | 0.667 | 8.67 | 0.258 |
| B1 · self-check alone | 0.141 [0.074, 0.25] | 0.812 [0.67, 0.93] | 0.871 | 0.216 [0.091, 0.38] | 0.425 [0.28, 0.57] | 0.667 | 9 | 0.25 |
| A8 · A6 + clarify branch | 0.137 [0.1, 0.26] | 0.776 [0.6, 0.92] | 0.938 | 0.208 [0.1, 0.35] | 0.475 [0.33, 0.62] | 0 | 7 | 0.283 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.319, 0.09], AUROC [-0.067, 0.501], AURC [-0.288, -0.0], reliability score [0.1, 0.325]
- vs A0 (system as is): reliability score [0.017, 0.425], unsafe answers / run [-8.333, -1.0]

**Paired differences, A8 · A6 + clarify branch vs A0** (system as is): reliability score [0.033, 0.458], unsafe answers / run [-8.333, -1.0]


Run-to-run action agreement: {'test': 0.9}