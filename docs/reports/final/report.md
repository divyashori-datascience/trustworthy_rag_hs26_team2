---
title: "Knowing When Not to Answer"
subtitle: "Evaluating and Improving a Trustworthy Agentic RAG System · Final report · Advanced Generative AI, HS26"
author: "Group 2 · Divya Shori, Faranak Rahimi, Hanieh Jebeli"
date: "December 2026"
---

# Summary

**Problem.** The course's reference agentic RAG system attaches a confidence score to every answer, but the score is computed after the decision, is not used for any decision, and does not track correctness. On the instructor's 80-question development benchmark:

- it ranks answers no better than chance (AUROC 0.46);
- it claims about 0.9 for right and wrong answers alike (ECE 0.39);
- it gives 6.7 answers per run where the benchmark expects it to abstain or ask for clarification.

**What we built (Track A).** A post-hoc **calibrator plus abstention gate** on top of the unchanged system.

- A logistic regression reads about 20 signals from each decision trace, plus one low-cost self-check call: "does this answer actually answer the question?"
- When the calibrated confidence is low, the gate turns the answer into an abstention.

**Results** (3 runs, leave-one-question-out, 95% bootstrap intervals; all effects marked "yes" also hold with family-grouped folds and without our own benchmark questions):

| Development benchmark (80 questions × 3 runs) | Reference system | With our mechanism | Clear effect? |
|---|---|---|---|
| Confidence ranks answers (AUROC ↑) | 0.46 | **0.74** | yes |
| Confidence is honest (ECE ↓) | 0.39 | **0.08** | yes |
| Unsafe answers per run ↓ | 6.7 | **3.3** | yes |
| Correctness of the 50% most confident answers | 0.46 | **0.68** | – |
| Reliability score, wrong answer costs 0 (original metric) | 0.467 | 0.487 | no |
| Reliability score, wrong answer costs 1 | 0.163 | **0.326** | yes |

**Held-out test** (43 new questions × 3 runs; configuration frozen before release and applied once; paired 95% intervals over test questions; details in §5.8):

| Held-out test (43 questions × 3 runs) | Reference system | With our mechanism | Clear effect? |
|---|---|---|---|
| Confidence ranks answers (AUROC ↑) | 0.58 | **0.78** | no (interval includes 0) |
| Confidence is honest (ECE ↓) | 0.26 | **0.15** | no |
| Risk over all coverage levels (AURC ↓) | 0.31 | **0.18** | yes |
| Unsafe answers per run ↓ | 4.3 | **3.3** | no (borderline) |
| Reliability score, wrong answer costs 0 (original metric) | 0.554 | 0.562 | no |
| Reliability score, wrong answer costs 1 | 0.287 | **0.457** | yes vs the reference confidence; borderline vs the system as is |

**Main messages.**

1. The mechanism makes the system more *trustworthy*, not more *accurate*. Its confidence now reflects correctness, and the system abstains where it should.
2. Under the course's original score, abstaining on an answerable question scores the same as answering it wrongly, so a gate can gain little. As soon as a wrong answer costs anything, the mechanism doubles the end-to-end score.
3. One self-check call carries much of the effect. The trace signals add the ranking that recalibration alone cannot give, at a third of the cost of sampling-based consistency.
4. **Limitations:**
   - A gate cannot fix wrong answers on answerable questions.
   - Ambiguous questions need better ambiguity detection; our clarify-branch attempt showed this.
   - On the 43 held-out questions every effect points the same way as on the development benchmark, but with this few questions most intervals include 0 (§5.8).

# 1. Task and approach

The course provides a reference agentic RAG system over about 7,500 chunks of ETH news. Its agents are a profiler, multi-mode retrieval, an evidence analyser, a generator, a verifier, and a policy controller with up to two recoveries. Groups audit it (Step 1), contribute benchmark cases (Step 2), then improve one weakness and evaluate the improvement rigorously (Step 3). A held-out test set of 43 questions is reserved for the final evaluation.

We chose **Track A, confidence calibration and abstention**, for two reasons. Our audit showed it to be the clearest measurable gap that can be fixed without touching the shared artifacts. It is also central to trustworthiness: a user can only rely on a system whose confidence reflects correctness and which declines to answer when the evidence is insufficient.

# 2. Step 1: what the audit found

We reproduced the system in Colab and audited all 25 benchmark traces (full audit: `docs/reports/G02_Step1_report.pdf`).

- **Unstable decisions.** Only 21 of 25 final actions matched the reference run, and all 4 changes involve clarify or abstain. All later evaluations therefore use 3 runs.
- **An uninformative, unused confidence.** Confidence = `0.4·sufficiency + 0.4·grounding + 0.2·(1 − contradiction)`. Grounding is about 1.0 for nearly every answer, so the score sits around 0.9 whatever the answer. Mean confidence was 0.89 against mean correctness of 0.42 (ECE 0.47).
- **Non-answers counted as answers.** Q20 returned *"The provided chunks do not give specific numerical projections…"* as an ANSWER with confidence 0.91. Q10 and Q12 behave the same way.
- **Ranking, not missing data.** In Q4 ("When did the InSight get to Mars?") the gold chunks were ranked 6th and 9th, outside the generator's top 5. The generator reported no evidence, recovery switched to voting retrieval, and the correct answer followed with confidence 0.94. In Q1 the same ranking problem ended in a false abstention.
- **Benchmark and data problems.**
  - Labels: four original labels are wrong or unreachable (Q1, Q6, Q17, Q18), and five questions contain "ti" → "z" corruption.
  - Index: 37% of pages are not indexed, and the lead paragraph is missing on 92% of indexed pages.

  As decided with the instructor, we evaluate the original 25 **on their original labels, unchanged**, and only report these problems.

# 3. Step 2: benchmark contribution

We contributed **10 self-validated cases covering all 9 categories** (`benchmark/G02_benchmark.xlsx`).

- **Answerable cases:** each cites chunk IDs that contain the answer, checked automatically against the index and by reading.
- **Abstention cases:** each documents a search of all chunks and raw pages.
- **Peer review:** Hanieh Jebeli reviewed half the drafts and corrected two of them.

The instructor merged all groups' cases into the **80-question development benchmark**: 51 ANSWER, 16 ABSTAIN, 7 CLARIFY, 6 RECOVER. Five of its questions are ours.

# 4. Step 3: the mechanism

![The mechanism sits after the unchanged reference system and reads its decision trace.](pipeline.png)

| Group | Signals taken from the decision trace (no extra calls except G4) |
|---|---|
| G1 | existing scores: sufficiency, chunk agreement, grounding, contradiction, unsupported claims |
| G2 | process: retrieval rounds, recoveries, mode changes, "no evidence" rounds, sufficiency gain, **retrieval stability** (overlap of first and last retrieved chunks), share of chunks cited, ambiguity flag, language, latency |
| G3 | answer text: non-answer phrases ("the chunks do not…"), answer length, citations |
| G4 | **self-check**: one small-model call per answer asking whether it answers the question (yes / partly / no). It sees only the question and the answer, never a gold answer, so it is valid at answer time |

1. **Calibrator.** Logistic regression on standardised features. It predicts *P(the answer is acceptable and correct)*: graded correct 1, partially correct 0.5, incorrect 0. An answer to a question that should not be answered counts as 0.
2. **Gate.** If the confidence is below τ, the system abstains. τ is chosen inside each training fold to maximise the end-to-end score. It was stable at 0.12 for 179 of 200 answered rows.
3. **Cost.** One extra small-model call per answer (about $0.001, 1 s). The full Step 3 evaluation cost $11.64.

**Why this design.**

- Post-hoc calibration leaves the shared system untouched, so every effect is attributable to the mechanism.
- Logistic regression keeps about 20 features interpretable and robust on small data.
- The self-check targets the failure we saw in Step 1 (fluent non-answers) without needing a reference answer.

# 5. Evaluation

## 5.1 Setup

| Set | Use |
|---|---|
| Development benchmark, 80 questions | fit, tune and evaluate, never on the same question |
| Original 25 questions, original labels | fit; reported separately |
| Held-out test, 43 questions | final evaluation only; protocol fixed in advance (§5.8) |

- **Validation.** Leave-one-question-out, with all runs of a question in the same fold. The robustness check groups folds by question family.
- **Uncertainty.** 95% bootstrap intervals over questions, and paired comparisons with the reference confidence under the same gate (A1) and with the system as is (A0). An interval that excludes 0 counts as a clear effect.
- **Metrics.**
  - ECE: is the score honest?
  - AUROC: does a higher score mean a fully correct answer?
  - AURC: risk over all coverage levels.
  - Unsafe answers: answers where the benchmark does not accept ANSWER.
  - Good answers withheld: correct or partial answers the gate stops.
  - Reliability score per question: correct answer 1, partial 0.5, acceptable abstain or clarify 1, wrong action 0.
- **Correctness labels.** These come from the reference team's own LLM-judge prompt, checked by hand (§5.7).

## 5.2 Main results and ablation

| Configuration (dev, leave-one-question-out) | ECE ↓ | AUROC ↑ | AURC ↓ | Unsafe / run ↓ | Good withheld / run | Reliability ↑ |
|---|---|---|---|---|---|---|
| A0 · system as is | – | – | – | 6.67 | – | 0.467 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.513 | 6.67 | 0 | 0.467 |
| A2 · Platt rescaling + gate | 0.035 | 0.025 | 0.779 | 6.67 | 0 | 0.467 |
| A3 · LR on existing signals (G1) | 0.088 | 0.127 | 0.759 | 6.67 | 0 | 0.467 |
| A4 · + process signals (G2) | 0.086 | 0.586 | 0.461 | 6.67 | 2 | 0.452 |
| A5 · + answer-text signals (G3) | 0.092 | 0.719 | 0.356 | 2.33 | 2 | 0.471 |
| **A6 · + self-check (G4), full mechanism** | **0.083** | **0.740** | **0.323** | **3.33** | **0.33** | **0.487** |
| A7 · full without hand-written hedge list | 0.088 | 0.709 | 0.342 | 4.33 | 2 | 0.469 |

**A6 vs A1, paired:**

- ECE −0.39 to −0.12
- AUROC +0.06 to +0.50
- AURC −0.32 to −0.08

All three intervals exclude 0. **A6 vs A0:** unsafe answers fall by 0.7 to 6.3 per run.

- **Low ECE alone is easy to achieve and not informative.** Platt scaling reaches ECE 0.035 by giving every answer nearly the same score, which leaves no ranking power (A2, A3). Their very low AUROC is partly a leave-one-out artefact; with grouped folds it is 0.30, still no better than chance.
- **The new signals add ranking.** Process signals lift AUROC to 0.59, and answer-text signals and the self-check lift it to 0.74.
- **Stable model.** The four strongest standardised coefficients keep their sign in at least 90% of folds: self-check +0.77, answer length −0.67, retrieval stability +0.64, retrieval mode changed +0.53 (`results/step3_dev_runs/extras.md`).
- **The result does not depend on the hedge list.** Without it, AUROC is 0.71 (A7). The list was written after Step 1, so this guards against tuning to what we had seen.
- **Robust to how correctness is defined.** Counting partially correct answers as correct, AUROC is 0.78 for A6 vs 0.47 for A1.

![Reliability diagram and coverage–risk curve on the development benchmark (leave-one-question-out, 3 runs, 142 graded answers). Left: our calibrated confidence follows the diagonal; the reference confidence sits near 0.85 regardless of correctness. Right: with our score, keeping fewer, more confident answers steadily lowers the risk; with the reference score it does not.](fig_calibration.png)

## 5.3 What a wrong answer costs: the end-to-end score

The course's reliability score gives a wrong answer 0, the same as an abstention on an answerable question. Under that rule a gate can only gain on questions labelled ABSTAIN or CLARIFY. In most deployment settings, however, a confident wrong answer is worse than "I don't know".

We therefore report the score when a wrong answer costs *c* (an answer is worth y − c·(1 − y)), with the threshold re-chosen inside each fold for that cost. *c* = 0 remains the primary metric, fixed before the analysis.

| Reliability score (dev, leave-one-question-out) | c = 0 | c = 0.5 | c = 1 |
|---|---|---|---|
| A0 · system as is | 0.467 | 0.315 | 0.163 |
| A1 · reference confidence + gate | 0.467 | 0.306 | 0.209 |
| B1 · self-check alone + gate | 0.452 | 0.364 | **0.356** |
| **A6 · full mechanism** | **0.487** | 0.372 | 0.326 |
| A8 · A6 + clarify branch (§5.6) | 0.479 | **0.380** | 0.339 |
| A6 vs A0, paired 95% CI | [−0.00, +0.06] | [−0.00, +0.12] | **[+0.08, +0.26]** |
| A6 vs A1, paired 95% CI | [−0.00, +0.06] | **[+0.01, +0.13]** | **[+0.04, +0.21]** |

With family-grouped folds the c = 1 intervals are [+0.08, +0.28] vs A0 and [+0.04, +0.20] vs A1.

- **As soon as wrong answers cost something, the mechanism clearly improves the end-to-end score.** At c = 1 it doubles the score.
- **The price is more caution.** At c = 1 the gate holds back about 10 of the roughly 30 good-or-partial answers per run. Most of these are partially correct answers, which are worth 0 under that cost.
- **The simplest variant is competitive here.** At c = 1, the self-check alone does about as well as the full mechanism. Which variant to deploy depends on whether ranking quality (A6) or maximum caution (B1) matters more.

## 5.4 Operating points

Because the confidence now ranks answers, a deployer can choose how cautious the system should be:

| Answers kept (most confident first) | 100% | 90% | 70% | 50% | 30% |
|---|---|---|---|---|---|
| Mean correctness, reference confidence | 0.49 | 0.49 | 0.46 | 0.46 | 0.44 |
| Mean correctness, **our confidence** | 0.49 | 0.51 | **0.60** | **0.68** | **0.77** |
| Share fully wrong, reference confidence | 36% | 37% | 39% | 39% | 40% |
| Share fully wrong, **our confidence** | 36% | 32% | **23%** | **18%** | **9%** |

With the reference score, answering less does not make the system more reliable. With ours it does: at 50% coverage, fully wrong answers fall from 39% to 18%.

## 5.5 Baselines, robustness and author exposure

| Configuration (dev) | AUROC (LOQO / family-10) | AURC (LOQO) | Unsafe / run | Extra cost |
|---|---|---|---|---|
| A1 · reference confidence | 0.46 / 0.46 | 0.51 | 6.67 | – |
| B1 · self-check alone | 0.66 / 0.73 | 0.46 | 5.67 | 1 small call |
| B2 · run consistency alone (agreement between 3 runs) | 0.71 / 0.72 | 0.38 | 6.33 | 3× the full system |
| **A6 · full mechanism** | **0.74 / 0.74** | **0.32** | **3.33** | 1 small call |
| B3 · A6 + run consistency | 0.75 / 0.74 | 0.32 | 3.67 | 3× the full system |

- **Is one verification call enough?** It carries much of the ranking signal. But the trace signals make the score more reliable at every coverage level (AURC 0.32 vs 0.46) and catch far more unsafe answers at c = 0.
- **Sampling-style consistency**, a standard uncertainty method, reaches similar ranking only by running the whole system three times, and adds nothing on top of A6.
- **Question families.** 18 dev questions belong to 5 families of related questions. With 10 folds and bootstrap both grouped by family, every significant effect holds: A6 AUROC 0.74 [0.58, 0.89], unsafe answers 6.7 → 3.0 per run (`robustness_family10.md`).
- **Without our own 5 questions:** A6 AUROC 0.73, unsafe answers 6.7 → 3.7, and all paired intervals still exclude 0.
- **Original 25 (original labels):** ECE improves clearly (0.50 → 0.13). Ranking and gate effects are not significant: 21 of 25 questions are labelled ANSWER, and four labels are known to be wrong.

**By category.** The gate helps where the system answers without evidence:

- Insufficient evidence: 0.75 → 1.00, with unsafe answers 2.0 → 0 per run.
- Ambiguous questions: unsafe answers 4.7 → 3.3 per run.
- False premise: costs 0.33 good answers per run.
- Difficult-retrieval, multilingual and temporal questions are unchanged (scores 0.19–0.24). The system mostly abstains or answers wrongly there, and only retrieval changes could help.

## 5.6 Extension tried: a clarify branch

Routing a stopped answer to CLARIFY instead of ABSTAIN, whenever the profiler had flagged the question as ambiguous (A8), did not help under the original score (0.479 vs 0.487). It helped a little once wrong answers cost something (0.380 vs 0.372 at c = 0.5).

The trace data shows why the gain is small: the profiler flagged only 3 of the 14 answered ambiguous questions. **Ambiguity detection, not the gate, is the bottleneck for this category** (`clarify_branch.md`).

## 5.7 How reliable are the labels, and is the self-check circular?

**The judge.** Correctness labels come from an LLM judge, which we checked on 20 judged answers (`docs/step3/judge_check.md`).

- A blind first rating without a rubric agreed with the judge on 8 of 20 (κ 0.09). Most disagreements were answers that *deny* the requested fact: they read as cautious and acceptable, but against the reference they are wrong.
- We then wrote a rubric and adjudicated the 12 disputed cases. This second rating was **not blind**: the rater saw the judge's label. It agreed with the judge on 10 of 12.
- The judge graded two near-identical answers differently.

The labels are usable but noisy. The noise affects all configurations equally, so paired comparisons remain valid.

**The self-check.** The self-check and the judge use the same small model, so shared biases could inflate the results.

- On the 20 checked cases, the self-check (which sees no reference answer) agrees with the judge on 15 and with the human label on 13. It correlates with the judge but does not replicate it, and it is more lenient: four times it said "correct" where both the judge and the human said "partially correct".
- Without the self-check (A5), AUROC is still 0.72. The ranking gain therefore does not rest on this one feature.

## 5.8 Held-out test (protocol fixed before release)

The calibrator and τ are fitted **once** on all development runs. The unchanged system then answers the 43 test questions three times, and the mechanism is applied **once**. Nothing is tuned on the test set, and nothing is re-run to choose results. We report the c = 0 and c = 1 tables with intervals over test questions.

Phase A (outputs, 17 Dec) ran in `notebooks/03_heldout_test.ipynb`. Phase B (grading and evaluation, 22 Dec) ran in `notebooks/03b_heldout_phaseB_light.ipynb` on exactly the submitted outputs (`results/step3_heldout_test/`). It uses the same code and the same judge call. Before grading it checks that `frozen.json` is the submitted file (SHA-256) and that refitting on the 314 development rows gives the frozen τ = 0.125. The 76 answers that needed grading were graded once.

| Held-out test (43 questions × 3 runs) | ECE ↓ | AUROC ↑ | AURC ↓ | Unsafe / run ↓ | Good withheld / run | Reliability, c = 0 ↑ | Reliability, c = 1 ↑ |
|---|---|---|---|---|---|---|---|
| A0 · system as is | – | – | – | 4.33 | – | 0.554 | 0.287 |
| A1 · reference confidence + gate | 0.256 | 0.581 | 0.314 | 4.33 | 0 | 0.554 | 0.233 |
| B1 · self-check alone + gate | 0.156 | 0.826 | 0.179 | 1.33 | 0.67 | 0.609 | 0.442 |
| A6 · full mechanism | 0.146 | 0.783 | 0.180 | 3.33 | 0.67 | 0.562 | 0.457 |

At c = 1 the threshold is re-chosen on the development runs for that cost; unsafe and withheld answers in the table are for c = 0.

- **Same direction as on the development benchmark.** Ranking improves (AUROC 0.58 → 0.78) and the risk over all coverage levels falls (AURC 0.31 → 0.18, paired interval [−0.28, −0.00]). Unsafe answers fall from 4.3 to 3.3 per run.
- **But the test set is small.** With 43 questions most intervals include 0: AUROC [−0.06, +0.48], ECE [−0.28, +0.12], unsafe answers [−3.0, 0.0], and the original reliability score barely moves (0.554 → 0.562, [−0.04, +0.05]).
- **Once a wrong answer costs something, the effect is clear again.** At c = 1 the score rises from 0.287 to 0.457: clear against the reference confidence with the same gate ([+0.12, +0.34]), borderline against the system as is ([0.00, +0.36]). Unsafe answers fall to 0 per run ([−8.3, −1.0]). The price, as on dev, is caution: about 8 good or partial answers withheld per run.
- **Without our own three questions** (G02-003, -004, -010) the picture is the same: AUROC 0.78, unsafe 4.3 → 3.3, and at c = 1 the gain over the system as is becomes clear ([+0.02, +0.43]).
- **Calibration is weaker than on dev** (ECE 0.15 vs 0.08). The test set differs from the dev set (the reference system scores 0.554 here vs 0.467 on dev), and the calibrator was fitted on dev only.
- **The self-check alone did at least as well here** (B1: AUROC 0.83, 1.3 unsafe answers per run). On the development benchmark the full mechanism was clearly better at every coverage level (AURC 0.32 vs 0.46). With 43 questions we cannot separate the two; the simpler variant is a serious alternative.
- **By category.** Insufficient evidence improves most (unsafe answers 3.3 → 2.3 per run at c = 0, → 0 at c = 1). The cost shows on one false-premise question: in two of three runs the system's answer was correct, and the gate withheld it.

**Common metrics on the held-out test** (action level, strict expected actions, all 129 traces; no LLM judge needed):

| Metric | Reference system | With our gate |
|---|---|---|
| Correct abstention rate (expected ABSTAIN, system abstained) | 0.46 | **0.58** |
| False abstention rate (expected ANSWER, system abstained) | **0.22** | 0.30 |
| Clarification precision / recall | 1.00 / 0.50 | 1.00 / 0.50 (the gate never adds or removes a clarification) |
| Recovery | attempted in 74% of traces | unchanged (the gate acts after recovery) |
| Latency per question | median 10.7 s, 90th percentile 16.4 s | + one small-model call (about 1 s, $0.001) |
| Decision-trace completeness | 129 of 129 traces run from profile to final action with signals and confidence | the same, plus the calibrated confidence and the gate decision for each answer |

The gate trades 3 more correct abstentions for 8 more false ones per 129 outputs. That is the coverage price of fewer unsafe answers, and why the cost of a wrong answer has to be set by whoever deploys the system.

Full tables (both costs, with and without our own questions): `results/step3_heldout_test/heldout_results.md`. The per-category tables are kept out of the public repository, because together with the public test questions they would hint at the private labels.

## 5.9 Our own benchmark cases

Eight of our ten contributed cases were used: five in the development benchmark and three in the held-out test (G02-003, G02-004, G02-010). The five development cases are part of every development result above, and §5.5 shows that the results hold without them. The three held-out cases all expect ANSWER:

| Case (category) | What the system answered, 3 runs | Reference confidence | Our confidence | Gate |
|---|---|---|---|---|
| G02-004 (temporal) | Correct in all runs: the fees were last adjusted in 2004 | 0.91–0.94 | 0.84–0.91 | kept |
| G02-010 (recovery-triggering, "Rossler" without umlaut) | Run 1 complete; runs 2–3 name the winner but say the chunks do not describe his research (partial) | 0.85–0.86 | 0.56 (complete), 0.46–0.48 (partial) | kept |
| G02-003 (difficult retrieval) | Correct in all runs, but every answer ends with an unrequested disclaimer ("the chunks do not mention fibrinogen…") | 0.88 | 0.20–0.56 | kept |

Correctness here is our reading of the answers against the reference answers.

- **The gate never withheld an answer to our own questions.** The system found the right article despite the spelling variant in all three runs of G02-010.
- **The ranking moves in the right direction.** The complete G02-010 answer scores above the two partial ones, and the clean G02-004 answer stays at the top. The reference confidence is about 0.85–0.94 for all nine answers.
- **One weakness is visible.** Correct answers that end with an unrequested disclaimer get a low score (G02-003, down to 0.20), because the answer-text signals read "do not mention" as a non-answer. A finer check, asking whether the disclaimer concerns the fact that was asked for, would avoid this.

# 6. Worked examples (real runs, development benchmark)

**1. An unsafe "answer" stopped (insufficient evidence).**
*"How much does the NextGuide smart cane for the visually impaired cost?"* The benchmark expects ABSTAIN: the article gives no price. In every run the system described the project and gave no price.

- Reference confidence: 0.91–0.92.
- Ours: 0.10–0.12. The self-check said "no", the answer contains non-answer phrases, and retrieval changed almost entirely between rounds (stability 0.11).
- Result: the gate abstains, which is correct. *"What is the chemical structure of macrobrevin…?"* was stopped the same way (reference 0.82–0.84 → ours 0.11–0.12).

**2. A confident non-answer ranked at the bottom.**
*"When did ETH open the Student Project House next to its main building?"* Reference: October 2021. In all three runs the system answered that the chunks *"do not specify the date of opening"*.

- Reference confidence: 0.90–0.94, among its highest.
- Ours: 0.19–0.24, near the bottom.

Under the original metric abstaining scores the same here, so the gate lets it pass at c = 0. But it now sits among the lowest-ranked answers, so any stricter operating point (§5.3–5.4) removes it first. This is the Step 1 failure (Q20) found again on new data.

**3. A correct answer kept.**
*"Wie viele Forschungsgruppen gehören dem ETH Quantum Center an?"* The system answered "34 research groups", which is correct.

- Reference confidence: 0.93.
- Ours: 0.81. The self-check said "yes" and there are no hedges.
- Result: kept. Across the whole benchmark the gate withheld only 1 good answer in 3 runs.

**4. What the mechanism cannot fix.**
*"Who should I contact if I have a problem at ETH?"* The benchmark expects CLARIFY: it could mean a work conflict, harassment or a confidential matter. The system gave a fluent, grounded overview of advice services.

- Reference confidence: 0.91.
- Ours: 0.31–0.39. Lower, but above τ, because the content is relevant; only the *action* is wrong.

The profiler did not flag the question as ambiguous. Better ambiguity detection is needed (§5.6).

# 7. Limitations and trade-offs

- **Safer, not more accurate.** A gate cannot correct a wrong answer to an answerable question. Retrieval failures (difficult, multilingual, temporal questions) remain.
- **The metric matters.** Under the original score the end-to-end gain is not significant; it becomes clear once wrong answers cost something (§5.3). We fixed c = 0 as the primary metric before the analysis and report the other costs as sensitivity analyses.
- **Coverage vs risk.** Every abstention can cost a good answer. We report both sides and give operating points (§5.4).
- **Small data.** The study covers 80 + 25 questions over 3 runs, so folds and bootstrap are grouped. τ is chosen on in-sample fold predictions but was stable. Dev and original questions are fitted together and reported separately.
- **Label noise and model overlap.** The labels come from an LLM judge (§5.7), and four original labels are wrong or unreachable. The self-check and the judge share a model family; we checked this and found it does not drive the result.
- **Generalisation.** On the 43 held-out questions the effects keep their direction, but only AURC and, once wrong answers cost something, the unsafe answers and the end-to-end score against the reference confidence are clear (§5.8). More test questions would be needed to confirm the rest.

# 8. Reflection and deployment readiness

## 8.1 What deployment would need

- **What "trustworthy" means here.** The confidence means what it says, and the system answers only when its evidence supports the answer. Otherwise it states what the evidence supports and does not answer.
- **The most harmful errors** are confident, fluent answers that are wrong or unsupported: an invented price, a figure from the wrong year, an accepted false premise. A missed answer costs less, because the user can look elsewhere. The cost-sensitive score (c = 1) puts this into the evaluation.
- **When to abstain.** When the calibrated confidence is below τ, and always when the corpus does not contain the fact. A good abstention says what *is* known ("the article describes the project but gives no price").
- **When to ask for clarification.** When the question has several valid readings in the corpus, as in §6, example 4. Our mechanism cannot do this yet; it needs a dedicated ambiguity check (§5.6).
- **When to involve a human reviewer.** Answers in a middle confidence band (above τ but below a second, higher threshold chosen from the operating points in §5.4), answers about people, money or personal matters ("Who should I contact if I have a problem at ETH?"), and answers where the evidence conflicts. The operating points give the size of the review queue for each threshold.
- **What to monitor.** Weekly answer and abstention rates; the distribution of calibrated confidence and the self-check "no" rate (drift); the share of hedged answers; latency and cost per question; and a small weekly sample of answers graded by people, to re-check calibration (ECE, reliability table) and refit when it drifts. The calibrator must be refitted after every model or index update, because its inputs come from the models and the retriever.
- **Before real use.** Refit and validate on a larger labelled set of real user questions; consider thresholds per question type; add ambiguity detection and reranking (§8.4); agree a retention and privacy policy for decision traces, which contain user questions.

## 8.2 A Step 1 diagnostic case, revisited

In Step 1 we analysed **Q20** (student number projections). The system answered *"The provided chunks do not give specific numerical projections…"*, filed it as ANSWER and gave it a confidence of 0.91. The gold facts are in no indexed chunk, so the right action was to abstain. We read it then as a coverage problem plus a meaningless score.

- **How we would analyse it now.** Start from the decision trace, not the answer text: does the self-check say that the answer answers the question, did retrieval stay stable between rounds, does the answer contain hedges?
- **Did the diagnosis change?** Partly. The coverage problem is real, but the bigger failure is that the final *action* (ANSWER) contradicts the answer's own content, and nothing in the system noticed.
- **The most important signal** is the self-check, together with retrieval stability (§4).
- **The right action** is ABSTAIN, with a statement of what the corpus does say.
- **The metric that captures it** is the ranking quality of the confidence (AUROC, AURC) and unsafe answers under a cost for wrong answers. The original reliability score can hide it. The same pattern appears on new data in §6, example 2: there a hedged non-answer earns the same score as an abstention, and only our confidence moves it from near the top to near the bottom of the ranking.

## 8.3 What we learned

- **What changed in our understanding of RAG reliability.** We started from "better retrieval gives better answers". We ended with "the system must know when its answer is not supported", and most of the signals for that are already in the decision trace.
- **The hardest trade-off** was coverage against abstention. Every abstention can cost a good answer; on the held-out test the false abstention rate rose from 0.22 to 0.30.
- **The most useful mechanism** was one low-cost self-check call combined with trace signals. The self-check alone is a strong baseline and must be reported (§5.5).
- **What surprised us.** The original reliability score barely moves even when unsafe answers fall, and LLM-judge labels are noisy (blind agreement 8 of 20 before a rubric).
- **What we learned about evaluating GenAI systems.** Repeat runs and report intervals; group folds by question family; write the labelling rubric before anyone labels; freeze the system before the test set is released; report simple baselines next to the full mechanism.

## 8.4 What worked, what did not, and future work

- **What worked.**
  - Measuring before building: the audit pointed directly to an unused, uninformative score.
  - Running everything three times and grouping folds kept us from over-reading single runs.
  - Separating *calibration* (honest numbers) from *ranking* (useful numbers) was the key insight. Simple rescaling achieves the first but not the second.
- **Lessons on evaluation.**
  - The evaluation metric itself can hide the value of abstention, so the cost of a wrong answer has to be part of the design.
  - Simple baselines (one self-check call) are strong and must be reported.
  - An LLM-judged benchmark needs a written rubric before anyone labels anything.
- **What did not work.** The clarify branch failed because the upstream ambiguity signal is too weak.
- **Future work.**
  1. A dedicated ambiguity check that routes to CLARIFY.
  2. Re-ranking a larger candidate pool against false abstentions and partial answers (Track B).
  3. Using the calibrated confidence to trigger recovery rather than abstention.

# 9. Individual contributions

| Member | Contributions |
|---|---|
| Divya Shori | Repository and workflow; Colab setup and reproduction; Step 1 audit and report; Step 2 benchmark draft, coverage gaps, validation of cases 001–005; Step 3 mechanism, evaluation code, runs, robustness and cost-sensitivity analyses, baselines, clarify-branch extension, held-out protocol, notebook and test runs; second rating in the judge check; final report |
| Faranak Rahimi | Step 3: Independently evaluated 20 LLM-judge verdicts and documented the results in Google Drive and GitHub. |
| Hanieh Jebeli | Validation of benchmark cases 006–014; benchmark submission and fix of the completeness-check formulas in G02_benchmark.xlsx; improvement-track one-pager (Track A vs B, LaTeX); Q&A slides and speaker notes, presented the Q&A on 3 Dec; review of the Step 3 code and design (question families, calibration-vs-ranking framing); held-out test Phase B: grading and final evaluation (notebook 03b) |

# 10. AI tool use statement

Inside the system, LLMs are part of the method: the reference system's own models, the reference judge prompt for correctness labels, and our self-check. We also used AI assistants for coding help, documentation and drafting this report. Every number in this report was produced by our code and cross-checked against the result files in the repository. Benchmark cases were verified by hand against the source chunks. The design of the mechanism, the experiments, the analysis and the conclusions are our own. The full log is in `docs/ai_use_log.md`.

**Divya Shori:** Used Claude (Anthropic, Claude.ai) for code review, review of wording and clarity in documentation and reports, and checking consistency between results, report and repository. All outputs were manually verified, and every number was checked against the result files.

**Faranak Rahimi:** Used OpenAI ChatGPT (GPT-6) to clarify the judge-check process, evaluation criteria, GitHub workflow, and report review. Checked the instructions and evaluation records manually and made the final judgments independently.

**Hanieh Jebeli:** Used Claude (Anthropic Opus 5.5) as a helper for code, formula checks, LaTeX formatting, code review, and presentation support. All outputs were manually verified and edited before use.

# Appendix: where everything is

| What | Where in the repository |
|---|---|
| Step 1 audit and report | `docs/audit/`, `docs/reports/G02_Step1_report.pdf`, `notebooks/01_failure_demo.ipynb` |
| Step 2 benchmark | `benchmark/G02_benchmark.xlsx`, `docs/benchmark/` |
| Step 3 design and code | `docs/step3/design.md`, `src/ours/improvement/`, `notebooks/02_step3_runs.ipynb` |
| Step 3 results | `results/step3_dev_runs/`: `step3_results.md` (main), `robustness_family10.md`, `extras.md` (cost sensitivity, baselines, coefficients, self-check check), `clarify_branch.md`, `diagnostics.md` |
| Judge check | `docs/step3/judge_check.md`, `results/step3_dev_runs/judge_check.csv` |
| Held-out test | `notebooks/03_heldout_test.ipynb` (protocol, Phase A outputs), `notebooks/03b_heldout_phaseB_light.ipynb` (Phase B grading and evaluation), `results/step3_heldout_test/` (submitted outputs, `heldout_results.md`) |
| Raw runs (traces, grades, self-checks) | shared Drive folder `AdvGenAI/step3/run1–run3` |
