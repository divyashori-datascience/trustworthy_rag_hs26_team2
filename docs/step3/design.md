# Step 3: Calibrated confidence + abstention gate (Track A)

Group 2 · prepared for Q&A on 3 December 2026 · code: [`src/ours/improvement/`](../../src/ours/improvement) · runs: [`notebooks/02_step3_runs.ipynb`](../../notebooks/02_step3_runs.ipynb)

## 1. Bottleneck

The reference system's confidence doesn't tell good answers from bad ones (Step 1, reference run): mean confidence 0.89 against graded correctness 0.425 (ECE 0.47); correct answers average 0.90 and incorrect ones 0.87. The score is `0.4·sufficiency + 0.4·grounding + 0.2·(1 − contradiction)`. Grounding is about 1.0 for almost every answer, and no decision ever uses the score. Answers that say *"the evidence does not contain …"* still go out as ANSWER with confidence 0.91 (Q20).

## 2. Mechanism

A **post-hoc calibrator** on top of the unchanged reference system (same index, retrievers, prompts and policy), plus an **abstention gate**:

1. **Features from the decision trace** ([`features.py`](../../src/ours/improvement/features.py)). No extra model calls.

   | Group | Features |
   |---|---|
   | G0 | the reference confidence |
   | G1 | existing signals: sufficiency, chunk agreement, grounding, contradiction, number of unsupported claims |
   | G2 | process: retrieval rounds, recoveries, mode changes, generator "no evidence" rounds, sufficiency first and gain, ambiguity flag, language, latency |
   | G3 | answer text: hand-written hedge / non-answer phrases, answer length, number of citations |
   | G4 | **LLM self-check**: one Haiku call per answer, *"does this answer actually answer the question?"* (yes / partly / no). It sees only the question and the answer, never a gold answer, so it is a legitimate part of the mechanism at answer time |

   G2 also includes retrieval stability (overlap of the retrieved chunks between the first and last round) and the share of the final chunks the answer cites.

2. **Calibrator** ([`calibrate.py`](../../src/ours/improvement/calibrate.py)): logistic regression on standardised features. It predicts *P(the answer is acceptable and correct)*, trained on graded outcomes (correct 1, partial 0.5, incorrect 0). An answer the benchmark does not accept at all, e.g. one given to an abstain or clarify case, counts as 0. Simple baselines for comparison: Platt and isotonic on the reference confidence alone.

3. **Gate**: if the calibrated confidence is below τ, return ABSTAIN instead of the answer. τ is chosen to maximise the end-to-end reliability score on the training fold.

4. **Validation**: leave-one-question-out, with folds grouped by question across all runs. Every number on a question comes from a model and a τ fitted without that question.

## 3. Data and tuning rule

| Set | Use |
|---|---|
| Development benchmark, 80 questions (instructor, 27 Nov) | fit, tune and evaluate, leave-one-question-out. 16 ABSTAIN cases, 7 ABSTAIN-or-ANSWER, 7 CLARIFY |
| Original 25 questions, **original labels unchanged** | fit, and report separately. 21/25 expect ANSWER, so the gate can only lose here |
| Held-out test set, 43 questions | not used until the final evaluation |

The system only receives the question text, with no labels or notes. 5 of the 80 dev questions are ours (G02-001, 002, 006, 007, 009): we report results with and without them and disclose the author exposure.

## 4. Target metrics

| Metric | What it shows | Baseline (reference run) | Target |
|---|---|---|---|
| ECE ↓ | is the score honest? | 0.47 (0.54 counting answered clarify cases as wrong) | < 0.15 |
| AUROC ↑ | does a higher score mean a better answer? | 0.53 | > 0.75 |
| AURC ↓ | risk across all coverage levels | 0.59 (0.51 with the reference team's scoring) | clearly lower |
| Unsafe answers / run ↓ | answers where the benchmark expects ABSTAIN / CLARIFY | dev: to measure | fewer |
| Good answers withheld | cost of the gate | — | small |
| Reliability score ↑ | end-to-end value per question | dev: to measure | higher than as-is |
| Run-to-run agreement | stability (Step 1: 21/25) | — | report |

## 5. Ablation

| Step | Configuration | Question it answers |
|---|---|---|
| A0 | reference system as is | baseline |
| A1 | reference confidence + gate | does a threshold alone help? |
| A2 | Platt / isotonic on the reference confidence | is re-scaling enough? |
| A3 | LR on G0+G1 | do the existing signals carry more? |
| A4 | + G2 process signals | does *how* the system got there help? |
| A5 | + G3 answer-text signals (hand-written hedge list) | does detecting non-answers help? |
| A6 | + G4 LLM self-check (full mechanism) | does a learned "is this an answer?" check add to that? |
| A7 | full mechanism **without** the hand-written hedge list | does the result depend on phrases we picked after seeing Step 1? |

Calibration metrics (ECE, AUROC, AURC) of A2–A7 are the calibrator *without* the gate; the reliability score and unsafe answers show the effect *with* the gate. All numbers carry **95% bootstrap intervals over questions**, with all runs of a question resampled together. A6 is compared **pairwise** with A1 (same gate, reference confidence) and with A0 (system as is); an interval that excludes 0 counts as a clear effect. On the dev set we also break results down **by category**, to show where the gate helps (false premise, insufficient evidence) and what it costs (good answers withheld).

Each configuration is evaluated over 3 runs.

## 6. Results (29 Nov: 3 runs × 105 questions, $11.64)

Full tables: [`results/step3_dev_runs/step3_results.md`](../../results/step3_dev_runs/step3_results.md) · diagnostics: [`results/step3_dev_runs/diagnostics.md`](../../results/step3_dev_runs/diagnostics.md)

**Development benchmark (80 questions × 3 runs), leave-one-question-out, 95% intervals:**

| | ECE ↓ | AUROC ↑ | AURC ↓ | Unsafe answers / run ↓ | Good answers withheld / run | Reliability score ↑ |
|---|---|---|---|---|---|---|
| A0 system as is | – | – | – | 6.67 | – | 0.467 |
| A1 reference confidence + gate | 0.385 | 0.458 | 0.513 | 6.67 | 0 | 0.467 |
| **A6 full mechanism** | **0.083** | **0.74** [0.59, 0.88] | **0.323** | **3.33** | 0.33 | 0.487 |
| A7 full, no hedge list | 0.088 | 0.71 | 0.342 | 4.33 | 2 | 0.469 |

What this shows:
1. **The reference confidence is no better than chance at ranking answers** (AUROC 0.46, 95% CI 0.29–0.62) and badly calibrated (ECE 0.39).
2. **The full mechanism fixes both, clearly:** ECE −0.12 to −0.39, AUROC +0.06 to +0.50, AURC −0.08 to −0.32 vs A1. All three paired intervals exclude 0.
   **But note where each gain comes from.** The low ECE comes mainly from *recalibration*, not from our new signals: Platt scaling of the reference confidence alone already reaches ECE 0.035, by giving almost the same score to every answer (AUROC 0.025). The contribution of the new signals is **ranking**: AUROC 0.46 → 0.74 and AURC 0.51 → 0.32, which recalibration alone cannot achieve.
3. **The gate halves unsafe answers** (6.67 → 3.33 per run, interval −6.3 to −0.7) and withholds only 1 good answer in 3 runs. The overall reliability score rises only slightly (0.467 → 0.487, interval includes 0).
4. **By category:** *insufficient evidence* goes from 0.75 to 1.0 (all unsafe answers removed). On *ambiguous* questions the gate abstains where CLARIFY was expected, which removes unsafe answers but still scores 0. *False premise* loses 0.33 good answers per run. Other categories are unchanged.
5. **The result does not depend on the hand-written hedge list:** without it (A7) AUROC is 0.71 and AURC 0.34. The two strongest features are the LLM self-check and retrieval stability.
6. **Original 25 (labels unchanged):** calibration still improves clearly (ECE 0.50 → 0.13, interval excludes 0). Ranking and gate effects are not significant: with 21/25 ANSWER labels the gate has nothing to gain, as expected.
7. **Stability:** the same final action in all runs for 86% of dev questions and 92% of the original ones. 1 of 315 question runs failed (verifier JSON error).

**Next steps:**
- grouped 10-fold CV as a robustness check (done 13 Dec, `results/step3_dev_runs/robustness_family10.md`: every significant effect holds; A6 AUROC 0.74, unsafe answers 6.7 → 3.0 per run);
- hand-check of 20 judge verdicts (done, draft: `docs/step3/judge_check.md`);
- a CLARIFY branch for ambiguous questions (tried 13 Dec as A8, negative result: `results/step3_dev_runs/clarify_branch.md`);
- the final report and the evaluation on the held-out set.

## 6b. Expert-review analyses (13 Dec, `results/step3_dev_runs/extras.md`)

- **Cost of a wrong answer.** Under the original score a wrong answer and an abstention on an answerable question both score 0, so the gate can barely gain. With a cost c for wrong answers (answer value y − c·(1 − y), τ re-chosen in-fold), A6 vs A0 is +0.08 to +0.26 at c = 1 (0.163 → 0.326) and also beats A1. c = 0 stays the primary, pre-registered metric.
- **Baselines.** Self-check alone: AUROC 0.66 (family folds 0.73), AURC 0.46, and the best score at c = 1. Run consistency (needs 3 runs): AUROC 0.71, and it adds nothing on top of A6 (0.748).
- **Robustness.** AUROC with partial answers counted as positives: 0.78 vs 0.47. The top 4 coefficients keep their sign in ≥ 90% of family folds.
- **Circularity.** The self-check agrees with the judge on 15/20 judge-check cases and with the human label on 13/20. Without the self-check (A5), AUROC is 0.72.
- **Held-out protocol** fixed before release: `notebooks/03_heldout_test.ipynb`.

## 7. Trade-offs and risks (observed)

- **Question families (review, H. Jebeli):** the dev set has 5 families with more than one question, covering 18/80 questions (e.g. 7 about the ETH presidency, an EN/DE Climeworks pair). Leave-one-*question*-out keeps a held-out question's siblings in training, which can flatter the results. **Checked:** with 10 folds and bootstrap both grouped by `family_id`, all significant effects hold and the effect sizes barely change (`results/step3_dev_runs/robustness_family10.md`).
- **Gate threshold** τ is chosen on in-sample predictions of each training fold. It was stable (0.12 for 179/200 answered rows), so the impact is low; a nested choice would be stricter.
- **Pooled training:** the dev and original questions are pooled when fitting; results are reported separately.
- **AUROC definition:** a partially correct answer counts as negative (only fully correct answers are positives). AURC and ECE use the graded score (0.5).

- **Coverage vs risk:** every unsafe answer the gate removes can cost a good answer. We report both (*unsafe answers*, *good answers withheld*) and the full coverage–risk curve.
- **Original labels:** on the original 25 questions any extra abstention scores as wrong. We report them separately and don't tune for them.
- **Small data:** about 80 questions × 3 runs, and runs of the same question are not independent, hence grouped folds. We keep the model small: logistic regression, about 19 features.
- **Judge noise:** correctness comes from the reference LLM judge prompt. Spot check of 20 verdicts (`docs/step3/judge_check.md`): with a rubric, the judge agrees with the adjudicated label on 10 of the 12 disputed cases. A blind first rating without a rubric agreed on only 8/20 (κ 0.09), mostly because answers that deny the fact were read as acceptable. The judge also grades near-identical answers differently (cases 6 and 16), so the outcome labels are noisy.
- **Hedge features can be gamed, and are tuned to what we saw:** an answer can be wrong without hedging. That is why G3 is one rung of the ablation, and A7 tests the mechanism without it.
- **Self-check cost and latency:** one extra Haiku call per answer, roughly $0.001 and about 1 s. We report it in the efficiency numbers.
- **The gate abstains; it does not repair:** answer quality itself doesn't improve.
