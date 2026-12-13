# Step 3 handover: what we did, in plain words

*Group 2 · written 29 Nov 2026 by Divya Shori · for Faranak and Hanieh*

## The idea in three sentences

The reference system gives every answer a confidence score, but that score is almost the same (about 0.9) for right and wrong answers, so it is useless. We built a small model that reads each answer's decision trace and predicts how likely the answer is to be right; if that likelihood is too low, the system says "I don't know" instead of answering. The system itself is unchanged: same index, same prompts; we only add a check at the end.

## What came out (instructor's 80 dev questions, 3 runs each)

| In plain words | Before | After |
|---|---|---|
| Is the confidence honest? (calibration error, lower = better) | 0.39 | **0.08** |
| Does a higher confidence mean a better answer? (AUROC: 0.5 = coin flip, 1 = perfect) | 0.46 (no better than chance) | **0.74** |
| Answers given where the system should have said "I don't know" or asked back (per run) | 6.7 | **3.3** |
| Good answers wrongly held back (per run) | – | 0.3 |

- These differences are **real, not luck**: we checked with 95% intervals over questions.
- **Where the gain comes from:** making the confidence *honest* (low calibration error) is easy: simply rescaling the old score already does it, but then every answer gets almost the same score. Our new signals add what rescaling can't: the confidence now **sorts good answers from bad ones** (0.46 → 0.74). Say it this way on the slides.
- It works **best on "insufficient evidence" questions**: all bad answers there are gone.
- The **most useful signals** are:
  - a short extra AI check, "does this answer actually answer the question?";
  - whether the retrieved documents stay the same between search rounds.
- **On the original 25 questions** (labels kept as they are, as the instructor asked), the confidence becomes honest (0.50 → 0.13). Holding answers back can't gain anything there, because almost all of them expect an answer.
- The runs **cost $11.64** and took about 70 minutes.

## Where everything is

| What | Where |
|---|---|
| This summary + full design (mechanism, metrics, ablation, risks) | `docs/step3/HANDOVER.md`, `docs/step3/design.md` |
| Results tables | `results/step3_dev_runs/step3_results.md`; extra analyses (cost-sensitive scoring, baselines, coefficients) in `extras.md`; robustness in `robustness_family10.md` |
| Held-out test notebook (run when the test set arrives) | `notebooks/03_heldout_test.ipynb`: put the test file in Drive `AdvGenAI/step3_test/input/`, then run all |
| Costs, errors, which signals matter | `results/step3_dev_runs/diagnostics.md` |
| The code | `src/ours/improvement/` (features, calibrator, metrics, analysis) |
| Colab notebook that runs everything | `notebooks/02_step3_runs.ipynb` |
| Instructor's dev benchmark (80 questions) | `benchmark/dev/` |
| Raw runs: every trace, grade and self-check | Divya's Google Drive `AdvGenAI/step3/run1..run3/` (shared with you) |
| Judge check (20 verdicts, two human ratings) | `docs/step3/judge_check.md`, `results/step3_dev_runs/judge_check.csv` |

## Rules we follow (please keep them)

1. **Original 25 questions: never change their labels.** We report the label problems in the report, but we don't fix them (instructor, 19 Nov).
2. **The held-out test set (43 questions) is never used** for building or tuning. It's only for the final evaluation, when the instructor releases it.
3. **Every number is "leave-one-question-out":** a question is always scored by a model that never saw it, in any run. Don't tune anything by looking at the final table.
4. **The system only gets the question text**, never labels or notes.
5. **Git:** work on your own branch, open a pull request, and merge only after the other person reviews. Commit under your own name. **Never put the API key in code**; it lives only in Colab Secrets.
6. **Report honestly:** small or unclear effects are reported as they are (e.g. the overall score only went up from 0.47 to 0.49, which is not significant).

## Open tasks

| Task | Who | By |
|---|---|---|
| Push and merge the Step 3 branch (pull request `divya/step3-calibration` → `main`) | Divya (review: Hanieh) | Done 13 Dec |
| **Judge check:** for 20 answers, write your own verdict (correct / partially correct / incorrect) in `judge_check_FOR_FARANAK.csv` (now `results/step3_dev_runs/judge_check_faranak_raw.csv`). Use only the question, the reference answer and the system answer. Open the key file only afterwards, to compare. | Faranak | Done 30 Nov |
| Second rating of the 12 disputed judge-check cases (`judge_check.csv`, column `rater2_divya`) | Divya | Done 13 Dec |
| Slides for the 3 Dec Q&A: mechanism, results, trade-offs, ablation | Hanieh | Done 2 Dec |
| Robustness check: 10-fold cross-validation with folds **and** bootstrap grouped by `family_id` (`results/step3_dev_runs/robustness_family10.md`) | Divya | Done 13 Dec |
| Extension: clarify branch for ambiguous questions (A8). Tried 13 Dec, does not help, because the profiler rarely flags ambiguity (`results/step3_dev_runs/clarify_branch.md`) | Divya | Done 13 Dec |
| Extra analyses: cost-sensitive scoring, baselines, coefficient stability, self-check check (`results/step3_dev_runs/extras.md`) | Divya | Done 13 Dec |
| Held-out test: put the test file in Drive `AdvGenAI/step3_test/input/`, run `notebooks/03_heldout_test.ipynb` once | Divya | when the test set arrives |
| Final report: draft in `docs/reports/G02_Final_report_DRAFT.pdf` (source `docs/reports/final/report.md`). Team review, then fill in individual contributions and the AI-tool-use statement | all | **23 Dec (ILIAS)** |

## Words you'll see

- **Calibration / ECE:** if the system says "80% sure", is it right about 80% of the time? ECE is the average gap; 0 is perfect.
- **AUROC:** if you pick one right and one wrong answer, how often does the right one have the higher confidence? 0.5 means a coin flip, 1 means always.
- **AURC / coverage–risk:** if you only keep the most confident answers, how many mistakes are left? Lower is better.
- **Gate:** the "say I don't know if confidence is too low" rule. Its threshold is learned, about 0.12.
- **Ablation:** switching parts of the mechanism off one at a time, to see which part does the work (A0–A7 in the table).
- **Leave-one-question-out:** train on all other questions, test on the one left out, and repeat for every question.
