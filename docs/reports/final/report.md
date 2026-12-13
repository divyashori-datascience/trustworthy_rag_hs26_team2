---
title: "Knowing When Not to Answer"
subtitle: "Evaluating and Improving a Trustworthy Agentic RAG System · Final report · Advanced Generative AI, HS26"
author: "Group 2 · Divya Shori, Faranak Rahimi, Hanieh Jebeli"
date: "December 2026 · DRAFT for team review"
---

# Summary

We audited the course's reference agentic RAG system over the ETH news corpus, contributed ten benchmark cases, and built one improvement (Track A): a **calibrated confidence score with an abstention gate**. The reference system itself stays unchanged.

**The problem.** The reference system attaches a confidence score to every answer, but the score does not track correctness. On the instructor's 80-question development benchmark it ranks answers no better than chance (AUROC 0.46) and claims about 0.9 for right and wrong answers alike (ECE 0.39). The system also gives 6.7 answers per run where the benchmark expects it to abstain or ask back. No decision uses the score.

**What we built.** A logistic-regression calibrator reads about 20 signals from each decision trace, in four groups:

- the system's existing scores;
- process signals, such as how stable retrieval stays across rounds;
- signals from the answer text;
- one cheap self-check call: "does this answer actually answer the question?"

When the calibrated confidence is low, a gate turns the answer into an abstention.

**What it achieves.** Evaluated over 3 runs, leave-one-question-out, with 95% bootstrap intervals:

| Development benchmark (80 questions × 3 runs) | Reference system | With our mechanism | Clear effect? |
|---|---|---|---|
| Confidence ranks answers (AUROC ↑) | 0.46 | **0.74** | yes |
| Confidence is honest (ECE ↓) | 0.39 | **0.08** | yes |
| Risk over all coverage levels (AURC ↓) | 0.51 | **0.32** | yes |
| Unsafe answers per run ↓ | 6.7 | **3.3** | yes |
| Good answers withheld per run | – | 0.3 | – |
| Correctness of the 50% most confident answers | 0.46 | **0.68** | – |
| End-to-end reliability score ↑ | 0.467 | 0.487 | no |

These effects hold when folds and bootstrap are grouped by question family (§5.4) and when our own five benchmark questions are removed (§5.5).

**The honest boundary.** The mechanism makes the system *more trustworthy*, not *more accurate*. A gate can hold back a bad answer, but it cannot turn it into a good one. Our attempt to also route ambiguous questions to CLARIFY did not help (§5.6): the reference profiler rarely flags the ambiguous questions it answers. Ambiguity detection is the clearest next step.

# 1. Task and approach

The course provides a reference agentic RAG system: profiler, multi-mode retrieval, evidence analyser, generator, verifier and a policy controller with recovery. It also provides fixed retrieval artifacts over about 7,500 chunks of ETH news. Groups audit the system (Step 1), contribute benchmark cases (Step 2), and improve one weakness and evaluate it rigorously (Step 3). The held-out test set (43 questions) is reserved for the final evaluation.

We chose **Track A, confidence calibration and abstention**. Our audit showed it to be the clearest measurable gap that could be fixed without changing the shared artifacts. It is also central to trustworthiness: a user can only rely on a system whose confidence means something, and which declines when it should.

# 2. Step 1: audit of the reference system

We reproduced the system in Colab on the shared artifacts and audited all 25 benchmark traces. Full audit: `docs/reports/G02_Step1_report.pdf`.

- **Reproduction works but decisions are unstable.** 21 of 25 final actions matched the reference run, and the 4 that changed all involve clarify or abstain. A single run is not enough to compare systems, so all our evaluations use 3 runs.
- **Confidence is computed after the decision and drives nothing.** It is defined as `0.4·sufficiency + 0.4·grounding + 0.2·(1 − contradiction)`. Grounding is about 1.0 for nearly every answer, so the score sits around 0.9 regardless of correctness. On the original 25 questions, mean confidence was 0.89 against mean graded correctness of 0.42 (ECE 0.47).
- **Non-answers count as answers.** Q20 ("current projections for student numbers") returned *"The provided chunks do not give specific numerical projections…"* as an ANSWER with confidence 0.91. Q10 and Q12 behave the same way.
- **False abstention.** Q1 ("president of ETH in 2003") abstained in both runs although the answer chunk is in the index. It was retrieved but ranked outside the generator's top 5.
- **Benchmark and data problems.**
  - Labels: Q1 is labelled abstain but is answerable. Q6 and Q17 are labelled answer, but no chunk supports them. Q18's gold answer is not in the corpus. Five questions contain "ti" → "z" text corruption.
  - Index coverage: 37% of raw pages are not indexed, and the lead paragraph is missing on 92% of indexed pages.

  Following the instructor's decision (19 Nov), we evaluate the original 25 **on their original labels, unchanged**, and only report these problems.

**Decision trace (Q4, "When did the InSight get to Mars?").** BM25 retrieved 8 chunks (sufficiency 0.52). The generator reported `evidence_found=false`, because the gold chunks were ranked 6th and 9th, outside the top 5. Recovery rewrote the query and switched to voting retrieval (sufficiency 0.84). The generator then answered "26 November 2018", citing 2 chunks; the verifier gave grounding 1.00; final confidence was 0.94. The recovery loop worked here. It shows why ranking, not missing data, causes many partial answers.

# 3. Step 2: benchmark contribution

We contributed 10 self-validated cases covering all 9 categories: 6 ANSWER, 2 ABSTAIN, 1 CLARIFY, 1 RECOVER (`benchmark/G02_benchmark.xlsx`, `docs/benchmark/`).

- Every answerable case cites chunk IDs that contain the answer, checked automatically against the index and by reading the chunk.
- Each abstention case documents a search of all chunks and raw pages, not a failed top-k retrieval.
- Facts that exist only in raw HTML went to a separate coverage-gaps note.
- Hanieh Jebeli reviewed cases 006–014. Her review removed a name that appears in no chunk and replaced two chunks that described the wrong speech.

The instructor merged all groups' cases into an **80-question development benchmark** (27 Nov): 51 ANSWER, 16 ABSTAIN, 7 CLARIFY, 6 RECOVER, with 7 cases where ABSTAIN or ANSWER is acceptable. Five of the 80 are ours; §5.5 reports results without them.

# 4. Step 3: the mechanism

**Design principle:** post-hoc, on top of the unchanged reference system (same index, retrievers, prompts and policy). The system only ever sees the question text.

| Group | Signals taken from the decision trace |
|---|---|
| G0 | the reference confidence |
| G1 | existing signals: sufficiency, chunk agreement, grounding, contradiction, number of unsupported claims |
| G2 | process: retrieval rounds, recoveries, mode changes, "no evidence" rounds, sufficiency gain, retrieval stability (overlap of first and last retrieved chunks), share of chunks cited, ambiguity flag, language, latency |
| G3 | answer text: hedge / non-answer phrases ("the chunks do not…"), answer length, number of citations |
| G4 | **self-check**: one small-model call per answer asking whether the answer actually answers the question (yes / partly / no). It sees only the question and the answer, never a gold answer, so it is legitimate at answer time |

1. **Calibrator.** Logistic regression on standardised features. It predicts the graded correctness of an answer: correct 1, partially correct 0.5, incorrect 0. An answer to a question that should not be answered counts as 0.
2. **Gate.** If the calibrated confidence is below τ, the system abstains instead of answering. τ is chosen inside each training fold to maximise the end-to-end score. It came out at 0.12 for 179 of 200 answered rows.
3. **Cost.** One extra small-model call per answer, about $0.001 and 1 s. The whole Step 3 evaluation (3 runs × 105 questions, self-checks, grading) cost $11.64.

**Why this design.**

- Post-hoc calibration is cheap and leaves the shared system untouched, so every effect is attributable to the mechanism.
- Logistic regression keeps about 20 features interpretable and robust on small data.
- The self-check targets the failure we saw in Step 1 (fluent non-answers) without needing a reference answer.

# 5. Evaluation

## 5.1 Setup

| Set | Use |
|---|---|
| Development benchmark, 80 questions | fit, tune and evaluate, never on the same question |
| Original 25 questions, original labels | fit; reported separately |
| Held-out test, 43 questions | not used until the final evaluation |

- **Validation.** Leave-one-question-out with all runs of a question in the same fold, so every number comes from a model that never saw the question. The robustness check in §5.4 groups by question family instead.
- **Uncertainty.** 95% bootstrap intervals over questions, paired comparisons with the reference confidence under the same gate (A1) and with the system as is (A0). An interval that excludes 0 counts as a clear effect.
- **Metrics.**
  - ECE: is the score honest?
  - AUROC: does a higher score mean a correct answer? Only fully correct answers count as positives.
  - AURC: risk over all coverage levels.
  - Unsafe answers: answers where the benchmark does not accept ANSWER.
  - Good answers withheld: the cost of the gate.
  - Reliability score per question: correct answer 1, partial 0.5, acceptable abstain or clarify 1, wrong action 0.
- **Correctness labels.** These come from the reference team's own LLM-judge prompt. We spot-checked them by hand (§5.7).

## 5.2 Main results and ablation (dev, leave-one-question-out)

| Configuration | ECE ↓ | AUROC ↑ | AURC ↓ | Unsafe / run ↓ | Good withheld / run | Reliability ↑ |
|---|---|---|---|---|---|---|
| A0 · system as is | – | – | – | 6.67 | – | 0.467 |
| A1 · reference confidence + gate | 0.385 | 0.458 | 0.513 | 6.67 | 0 | 0.467 |
| A2 · Platt rescaling + gate | 0.035 | 0.025 | 0.779 | 6.67 | 0 | 0.467 |
| A3 · LR on existing signals (G1) | 0.088 | 0.127 | 0.759 | 6.67 | 0 | 0.467 |
| A4 · + process signals (G2) | 0.086 | 0.586 | 0.461 | 6.67 | 2 | 0.452 |
| A5 · + answer-text signals (G3) | 0.092 | 0.719 | 0.356 | 2.33 | 2 | 0.471 |
| **A6 · + self-check (G4), full** | **0.083** | **0.740** | **0.323** | **3.33** | **0.33** | **0.487** |
| A7 · full without hedge list | 0.088 | 0.709 | 0.342 | 4.33 | 2 | 0.469 |

**Paired, A6 vs A1:**

- ECE −0.39 to −0.12
- AUROC +0.06 to +0.50
- AURC −0.32 to −0.08

All three intervals exclude 0. **A6 vs A0:** unsafe answers fall by 0.7 to 6.3 per run; the reliability score changes by −0.004 to +0.058, so the interval includes 0.

What the ablation shows:

- **Low ECE alone is easy and not enough.** Platt scaling of the old score reaches ECE 0.035, but only by giving almost every answer the same score, which leaves it no ranking power (A2, A3). The low AUROC of A2/A3 is partly an artefact of leave-one-out; with grouped folds it is 0.30–0.31 (§5.4), still no better than chance.
- **The new signals add ranking.** Process signals lift AUROC to 0.59, and the answer-text signals and self-check lift it to 0.74. The strongest standardised coefficients are the self-check (+0.77), retrieval stability (+0.70) and answer length (−0.67).
- **The result does not depend on our hand-written hedge list.** Without it, AUROC is 0.71 (A7). The list was written after Step 1, so this guards against tuning to what we had seen.

![Reliability diagram and coverage–risk curve on the development benchmark (leave-one-question-out, 3 runs, 142 graded answers). Left: our calibrated confidence follows the diagonal, while the reference confidence sits at about 0.85 regardless of correctness. Right: with our score, keeping fewer, more confident answers steadily lowers the risk; with the reference score it does not.](fig_calibration.png)

## 5.3 Operating points: trading coverage for reliability

Because the new confidence ranks answers, a deployer can choose how cautious the system should be. If the system answers only the most confident share of the questions it would otherwise answer:

| Answers kept (most confident first) | 100% | 90% | 70% | 50% | 30% |
|---|---|---|---|---|---|
| Mean correctness, reference confidence | 0.49 | 0.49 | 0.46 | 0.46 | 0.44 |
| Mean correctness, **our confidence** | 0.49 | 0.51 | **0.60** | **0.68** | **0.77** |
| Share fully wrong, reference confidence | 36% | 37% | 39% | 39% | 40% |
| Share fully wrong, **our confidence** | 36% | 32% | **23%** | **18%** | **9%** |

With the reference score, answering less does not make the system more reliable. With ours, it does: at 50% coverage, fully wrong answers drop from 39% to 18%.

## 5.4 By category, and robustness

| Category (dev) | Questions | Score as is → gated | Unsafe / run as is → gated | Good withheld / run |
|---|---|---|---|---|
| Insufficient evidence | 8 | 0.75 → **1.00** | 2.0 → **0** | 0 |
| Ambiguous / underspecified | 7 | 0.33 → 0.33 | 4.7 → 3.3 | 0 |
| Adversarial / false premise | 11 | 0.77 → 0.74 | 0 → 0 | 0.33 |
| Difficult retrieval, multilingual, temporal, standard factual, recovery, conflicting | 53 | unchanged | 0 → 0 | 0 |

The gate helps exactly where the system answers although the evidence is missing. It cannot help where the system abstains wrongly or retrieves badly (difficult retrieval 0.24, multilingual 0.19, temporal 0.21); those need retrieval changes, which are outside Track A.

**Robustness to question families.** 18 of the 80 dev questions belong to 5 families of related questions (e.g. 7 on the ETH presidency). Leave-one-question-out keeps a held-out question's siblings in training. We re-ran everything with 10 folds and bootstrap both grouped by family (`results/step3_dev_runs/robustness_family10.md`). For A6 the results are:

- AUROC 0.74 [0.58, 0.89]
- AURC 0.32
- ECE 0.086
- unsafe answers 6.7 → 3.0 per run

Every significant effect holds. The gains do not come from family leakage.

## 5.5 Author exposure and the original 25

- **Without our own 5 dev questions** (A6 vs A1): AUROC 0.73, AURC 0.35, ECE 0.085, and unsafe answers 6.7 → 3.7 per run. All paired intervals still exclude 0.
- **Original 25 questions, original labels:**
  - Calibration improves clearly: ECE 0.50 → 0.13, and the interval excludes 0.
  - Ranking and gate effects are not significant. With 21 of 25 questions labelled ANSWER, the gate has almost nothing to gain, and four labels are known to be wrong (§2).

## 5.6 Extension tried: a clarify branch (negative result)

Most unsafe answers left after the gate are on ambiguous questions, where the benchmark expects CLARIFY. We tested routing a stopped answer to CLARIFY instead of ABSTAIN whenever the reference profiler had flagged the question as ambiguous (A8). It did not help: the reliability score was 0.479 vs 0.487 for A6 (family-grouped: 0.477 vs 0.483), with more good answers withheld.

The trace data explains why. The profiler set its ambiguity flag on only 3 of the 14 answered ambiguous questions, so almost nothing could be routed. Even with perfect detection the ceiling is small, because the gate stops only about 1.3 ambiguous answers per run. **Ambiguity detection, not the gate, is the bottleneck for this category.** We report A8 as a documented negative result (code: `lr_G4+clarify`).

## 5.7 How reliable are the correctness labels?

All correctness labels come from an LLM judge. We drew 20 judged answers and rated them by hand (`docs/step3/judge_check.md`):

- A blind first rating without a rubric agreed with the judge on 8 of 20 (κ 0.09). Most disagreements were answers that *deny* the requested fact ("the chunks do not specify…"): read without the reference they look cautious and acceptable, but against the reference they are wrong.
- With an explicit rubric, a second rating of the 12 disputed cases agreed with the judge on 10.
- The judge itself graded two near-identical answers to the same question differently (correct vs partially correct).

The labels are usable but noisy. The noise affects every configuration equally, so paired comparisons stay valid, but absolute values carry extra uncertainty.

# 6. Worked examples (development benchmark)

All examples are real runs. For each one we give the question, what the system answered, the reference confidence, our calibrated confidence and the outcome.

**Example 1: an unsafe "answer" stopped (insufficient evidence).**
*"How much does the NextGuide smart cane for the visually impaired cost?"* The benchmark expects ABSTAIN: the indexed article describes the cane but gives no price. In every run the system answered with a description of the project and no price.

- Reference confidence: 0.91–0.92.
- Ours: 0.10–0.12. The self-check said "no", the answer contains non-answer phrases, and retrieval changed almost completely between rounds (stability 0.11).
- Result: the gate turns it into ABSTAIN, which is correct.

The same pattern held for *"What is the chemical structure of macrobrevin…?"* (reference 0.82–0.84 → ours 0.11–0.12, stopped).

**Example 2: a confident non-answer ranked at the bottom.**
*"When did ETH open the Student Project House next to its main building?"* Reference: October 2021. In all three runs the system answered that the chunks *"do not specify the date of opening"*.

- Reference confidence: 0.90–0.94, among its highest.
- Ours: 0.19–0.24, near the bottom.

The gate lets it through because abstaining would also score 0 here, but any user or downstream threshold now sees it as doubtful. This is the Step 1 failure (Q20) found again on new data and now caught by the score.

**Example 3: a correct answer kept with high confidence.**
*"Wie viele Forschungsgruppen gehören dem ETH Quantum Center an?"* The system answered "34 research groups", which is correct.

- Reference confidence: 0.93.
- Ours: 0.81. The self-check said "yes" and there are no hedges.
- Result: kept. The gate withheld only 1 good answer in 3 runs across the whole benchmark.

**Example 4: what the mechanism cannot fix (ambiguous question).**
*"Who should I contact if I have a problem at ETH?"* The benchmark expects CLARIFY, because it could mean a work conflict, harassment or a confidential matter. The system gave a fluent, well-grounded overview of advice services.

- Reference confidence: 0.91.
- Ours: 0.31–0.39. It is lower, but above τ, because the answer is relevant and grounded; only the *action* is wrong.

The profiler did not flag the question as ambiguous. A different case, *"How much does ETH's new building cost?"*, was stopped (0.06–0.07), but as ABSTAIN rather than the expected CLARIFY, so it still scores 0. Both cases point to ambiguity detection as the next step (§5.6).

# 7. Limitations and trade-offs

- **Safer, not smarter.** The end-to-end reliability score rises only from 0.467 to 0.487 (not significant). The gate removes unsafe answers but cannot correct wrong ones.
- **Coverage vs risk.** Every abstention can cost a good answer. We report both sides and the full coverage–risk curve, so the operating point is a deployer's choice (§5.3).
- **Small data.** The study covers 80 + 25 questions over 3 runs. Runs of one question are not independent, which is why folds and bootstrap are grouped. τ is chosen on in-sample fold predictions, but it was stable (0.12 in 179 of 200 rows).
- **Pooled training.** Dev and original questions are fitted together and reported separately.
- **Label noise.** The correctness labels come from an LLM judge (§5.7). Four original labels are known to be wrong and are left unchanged by design.
- **Cost and latency.** One extra small-model call per answer (about $0.001, 1 s).
- **Generalisation.** The final test is the held-out set. We fit the calibrator once on all dev data and apply it once, without further tuning. *[Held-out results: to be added when the test set is released.]*

# 8. Reflection

- **What worked.**
  - Measuring before building. The Step 1 audit pointed straight at an unused, uninformative confidence score.
  - Running every configuration three times and grouping folds kept us from over-reading single runs.
  - Separating *calibration* (honest numbers) from *ranking* (useful numbers) was the key insight: the trivial fix (Platt) gets the first and none of the second.
- **What did not.**
  - The clarify branch failed because the upstream ambiguity signal is too weak.
  - Our first look at judge reliability (κ 0.09) showed that "correct" needs a written rubric before anyone labels anything.
- **What we would do next.**
  1. A dedicated ambiguity check that routes to CLARIFY.
  2. Re-ranking a larger candidate pool to address false abstentions and partial answers (Track B), which a gate cannot fix.
  3. Using the calibrated confidence to trigger recovery instead of abstention.
- **On evaluating LLM systems.** Small benchmarks, unstable runs and noisy LLM judges make single numbers misleading. Paired comparisons, intervals and honest negative results were worth more than any single headline figure.

# 9. Individual contributions

| Member | Contributions |
|---|---|
| Divya Shori | Repository and workflow; Colab setup and reproduction; Step 1 audit (trace audit, diagnostic cases, failure taxonomy, index coverage) and report; Step 2 benchmark draft, coverage gaps and validation of cases 001–005; Step 3 mechanism, evaluation code, runs, robustness check, clarify-branch extension; second rating in the judge check; final report |
| Faranak Rahimi | Step 3 judge check: blind first rating of 20 LLM-judge verdicts *[team to complete]* |
| Hanieh Jebeli | Validation of benchmark cases 006–014; improvement-track one-pager (Track A vs B); Q&A 3 slides; review of the Step 3 code and design (question families, calibration-vs-ranking framing) *[team to complete]* |

# 10. AI tool use statement

*[Each member to complete from `docs/ai_use_log.md`: which tools, for which parts, and how the output was checked.]*

Inside the system, LLMs are part of the method: the reference system's own models, the reference LLM-judge prompt for correctness labels, and our self-check (G4). We also used AI assistants for coding help, drafting documentation and drafting this report. Every number in this report was produced by our code and cross-checked against the result files in the repository. Benchmark cases were verified by hand against the source chunks.

# Appendix: where everything is

| What | Where in the repository |
|---|---|
| Step 1 audit and report | `docs/audit/`, `docs/reports/G02_Step1_report.pdf`, `notebooks/01_failure_demo.ipynb` |
| Step 2 benchmark | `benchmark/G02_benchmark.xlsx`, `docs/benchmark/` |
| Step 3 design and code | `docs/step3/design.md`, `src/ours/improvement/`, `notebooks/02_step3_runs.ipynb` |
| Step 3 results | `results/step3_dev_runs/` (main results, diagnostics, robustness, clarify branch) |
| Judge check | `docs/step3/judge_check.md`, `results/step3_dev_runs/judge_check.csv` |
| Raw runs (traces, grades, self-checks) | shared Drive folder `AdvGenAI/step3/run1–run3` |
