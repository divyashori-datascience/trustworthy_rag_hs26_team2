# Extension A8: clarify branch (negative result)

**Idea.** When the gate stops an answer and the reference profiler has flagged the question as ambiguous (`ambiguity_flag`, already in every trace), return CLARIFY instead of ABSTAIN. τ is chosen inside each fold for this routed policy. No new model calls.

Code: `lr_G4+clarify` in `src/ours/improvement/step3.py` and `calibrate.py` (`fallback_score`).

## Results (dev, 80 questions × 3 runs)

| | Leave-one-question-out | | | Family-grouped 10-fold | | |
|---|---|---|---|---|---|---|
| | Reliability | Unsafe / run | Good withheld / run | Reliability | Unsafe / run | Good withheld / run |
| A0 · as is | 0.467 | 6.67 | – | 0.467 | 6.67 | – |
| A6 · full mechanism | **0.487** | 3.33 | 0.33 | **0.483** | 3.00 | 0.67 |
| A8 · A6 + clarify branch | 0.479 | 3.33 | 1.00 | 0.477 | 3.00 | 1.33 |

A8 vs A0, reliability score: [−0.026, +0.050] (leave-one-question-out) and [−0.031, +0.052] (family-grouped). The calibration metrics are identical to A6, because the same calibrator is used.

## Why it does not help

Final actions on the dev runs, broken down by the profiler's ambiguity flag:

| Ambiguous / underspecified questions (7 × 3 runs) | Flag 0 | Flag 1 |
|---|---|---|
| answered | 11 | 3 |
| clarified | 0 | 7 |

- When the system answers an ambiguous question, the flag is almost never set (3 of 14). So there is almost nothing to route to CLARIFY.
- Elsewhere the flag fires on questions that should be answered or abstained (1 answered false-premise row on dev; 17 answered rows on the original 25). Routing those to CLARIFY costs points, which pushes τ choices toward withholding more good answers.
- Even with perfect detection the ceiling is small: the gate stops only about 1.3 ambiguous answers per run.

**Conclusion:** the bottleneck for ambiguous questions is ambiguity *detection*, not the gate. A dedicated ambiguity check would be the next step.
