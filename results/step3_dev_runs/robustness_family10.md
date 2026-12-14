# Robustness check: 10-fold CV grouped by question family

Same three runs and the same code as `step3_results.md`. Two things change:

- **Folds:** 10 folds instead of leave-one-question-out. Questions on the same story (`family_id` in the dev benchmark) always stay in the same fold. A family's siblings can no longer help predict it.
- **Bootstrap:** the 95% intervals resample whole families instead of single questions.

Reproduce with:

```
python -m src.ours.improvement.step3 run1 run2 run3 --cv family10
```

The leave-one-question-out run in the same session reproduced `step3_results.md` exactly.

## Summary

| Full mechanism (A6) vs. reference confidence + gate (A1), dev | Leave-one-question-out | Family-grouped 10-fold |
|---|---|---|
| ECE | 0.083 (diff [−0.394, −0.123]) | 0.086 (diff [−0.390, −0.125]) |
| AUROC | 0.740 (diff [+0.057, +0.502]) | 0.740 (diff [+0.036, +0.494]) |
| AURC | 0.323 (diff [−0.321, −0.077]) | 0.320 (diff [−0.315, −0.082]) |
| Reliability score (A0 0.467) | 0.487 (diff [−0.004, +0.058]) | 0.483 (diff [−0.017, +0.056]) |
| Unsafe answers / run (A0 6.67) | 3.33 (diff [−6.33, −0.67]) | 3.00 (diff [−7.0, −1.0]) |
| Good answers withheld / run | 0.33 | 0.67 |

**Conclusion:** the gains do not come from family leakage. All the effects that were significant stay significant, and the effect sizes barely move. The overall reliability score is still not significantly better.

Leave-one-question-out had distorted AUROC for the near-signal-free configurations: A2 Platt scores 0.025 there and 0.30 here, A3 scores 0.13 there and 0.31 here. With grouped folds they come out at or below chance, as expected for a score that carries no signal. This doesn't change any conclusion about A6.

## Full output

# Step 3 results (3 runs, 10-fold CV grouped by question family, 95% bootstrap CIs over families)

## dev benchmark

| Configuration | ECE ↓ | AUROC ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | 0.467 [0.37, 0.56] | 6.67 | – | 0.594 |
| A1 · reference confidence + gate | 0.385 [0.27, 0.5] | 0.458 [0.29, 0.64] | 0.513 [0.38, 0.66] | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.594 |
| A2 · Platt + gate | 0.045 [0.011, 0.16] | 0.302 [0.15, 0.47] | 0.656 [0.53, 0.77] | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.594 |
| A2 · isotonic + gate | 0.067 [0.035, 0.18] | 0.374 [0.21, 0.55] | 0.566 [0.42, 0.72] | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.594 |
| A3 · LR existing signals + gate | 0.065 [0.034, 0.18] | 0.308 [0.16, 0.46] | 0.649 [0.52, 0.77] | 0.467 [0.37, 0.56] | 6.67 | 0 | 0.594 |
| A4 · + process signals | 0.072 [0.062, 0.17] | 0.635 [0.47, 0.78] | 0.412 [0.29, 0.55] | 0.446 [0.35, 0.54] | 5.33 | 2.67 | 0.536 |
| A5 · + answer-text (hedge list) | 0.088 [0.063, 0.19] | 0.736 [0.58, 0.86] | 0.329 [0.23, 0.46] | 0.479 [0.38, 0.57] | 2 | 1.67 | 0.498 |
| A6 · + LLM self-check (full) | 0.086 [0.068, 0.2] | 0.74 [0.58, 0.89] | 0.32 [0.22, 0.44] | 0.483 [0.39, 0.57] | 3 | 0.667 | 0.498 |
| A7 · full without hedge list | 0.094 [0.065, 0.2] | 0.724 [0.56, 0.88] | 0.326 [0.22, 0.45] | 0.473 [0.37, 0.56] | 4 | 2 | 0.498 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.39, -0.125], AUROC [0.036, 0.494], AURC [-0.315, -0.082], reliability score [-0.017, 0.056]
- vs A0 (system as is): reliability score [-0.017, 0.056], unsafe answers / run [-7.0, -1.0]

### By category (A6 · + LLM self-check (full) vs as is)

| Category | Questions | Score as is | Score gated | Unsafe as is | Unsafe gated | Good answers withheld |
|---|---|---|---|---|---|---|
| Adversarial / false premise | 11 | 0.771 | 0.714 | 0.0 | 0.0 | 0.67 |
| Ambiguous / underspecified | 7 | 0.333 | 0.333 | 4.67 | 3.0 | 0.0 |
| Conflicting evidence | 3 | 0.444 | 0.444 | 0.0 | 0.0 | 0.0 |
| Difficult retrieval | 12 | 0.236 | 0.236 | 0.0 | 0.0 | 0.0 |
| Insufficient evidence | 8 | 0.75 | 1.0 | 2.0 | 0.0 | 0.0 |
| Multilingual / code-switch | 7 | 0.19 | 0.19 | 0.0 | 0.0 | 0.0 |
| Recovery-triggering | 4 | 0.375 | 0.375 | 0.0 | 0.0 | 0.0 |
| Standard factual | 19 | 0.588 | 0.588 | 0.0 | 0.0 | 0.0 |
| Temporal | 8 | 0.208 | 0.208 | 0.0 | 0.0 | 0.0 |

## original benchmark (original labels, unchanged)

Each of the 25 original questions is its own family.

| Configuration | ECE ↓ | AUROC ↑ | AURC ↓ | Reliability score ↑ | Unsafe answers / run ↓ | Good answers withheld / run | Answered |
|---|---|---|---|---|---|---|---|
| A0 · as is (no gate) | – | – | – | 0.347 [0.22, 0.48] | 3 | – | 0.773 |
| A1 · reference confidence + gate | 0.497 [0.36, 0.63] | 0.675 [0.3, 0.99] | 0.522 [0.32, 0.76] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A2 · Platt + gate | 0.065 [0.004, 0.21] | 0.165 [0, 0.4] | 0.787 [0.61, 0.9] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A2 · isotonic + gate | 0.089 [0.029, 0.23] | 0.54 [0.12, 0.92] | 0.632 [0.4, 0.86] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A3 · LR existing signals + gate | 0.126 [0.018, 0.27] | 0.102 [0, 0.27] | 0.776 [0.6, 0.89] | 0.347 [0.22, 0.48] | 3 | 0 | 0.773 |
| A4 · + process signals | 0.251 [0.15, 0.38] | 0.182 [0.039, 0.51] | 0.653 [0.53, 0.82] | 0.327 [0.2, 0.46] | 3 | 1 | 0.733 |
| A5 · + answer-text (hedge list) | 0.133 [0.088, 0.27] | 0.53 [0.073, 0.96] | 0.571 [0.39, 0.74] | 0.313 [0.2, 0.43] | 3 | 1 | 0.68 |
| A6 · + LLM self-check (full) | 0.16 [0.097, 0.27] | 0.63 [0.42, 1] | 0.492 [0.38, 0.65] | 0.347 [0.22, 0.48] | 3 | 0 | 0.733 |
| A7 · full without hedge list | 0.166 [0.13, 0.26] | 0.585 [0.41, 0.9] | 0.512 [0.41, 0.64] | 0.347 [0.22, 0.48] | 2.67 | 0 | 0.747 |

**Paired differences, A6 · + LLM self-check (full)** (95% CI; an interval that excludes 0 is a clear effect):
- vs A1 (same gate, reference confidence): ECE [-0.473, -0.132], AUROC [-0.521, 0.554], AURC [-0.234, 0.155], reliability score [0.0, 0.0]
- vs A0 (system as is): reliability score [0.0, 0.0], unsafe answers / run [0.0, 0.0]

Run-to-run action agreement: {'dev': 0.863, 'original': 0.92}
