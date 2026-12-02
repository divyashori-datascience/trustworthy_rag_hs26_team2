# Final report outline (G02)

**Submission:** Wed 23 Dec, ILIAS: report PDF plus a link to this repo. Keep it concise.
**Team:** Divya Shori, Faranak Rahimi, Hanieh Jebeli

Each section lists its sources in the repo. Numbers come only from those files, never retyped from memory.

## 1. Introduction (½ page)
- Task: evaluate and improve a trustworthy agentic RAG system over the ETH news corpus.
- Our choice: Track A, calibrated confidence plus an abstention gate. Summary of the outcome: safer, not smarter.

## 2. Audit of the reference system (Step 1, about 1 page)
- Sources: `docs/reports/G02_Step1_report.pdf`, `docs/audit/`, `docs/audit/reproduction_note.md`
- Reproduction: 21/25 actions match.
- Failure taxonomy with 2–3 **decision traces** (required): Q4, Q1, Q18.
- Main bottleneck: confidence is computed after the decision, is never used, and does not separate right from wrong answers.
- **Label problems in the original 25:** describe them only. The labels stay unchanged (instructor, 19 Nov).

## 3. Benchmark (Step 2, ½ page)
- Sources: `benchmark/G02_benchmark.xlsx`, `docs/benchmark/`, `benchmark/dev/`
- Our 10 validated cases: categories, how we validated them, coverage gaps.
- The instructor's 80-question development benchmark, which includes 5 of our cases.

## 4. Improvement mechanism (Step 3, about 1 page)
- Source: `docs/step3/design.md` §1–4
- Calibrator on decision-trace features (G1–G4), gate threshold τ chosen inside the fold.
- Design choices and their alternatives: why post-hoc, why logistic regression, why the self-check.

## 5. Evaluation (about 1½ pages)
- Sources: `results/step3_dev_runs/step3_results.md`, `diagnostics.md`, `docs/step3/judge_check.md`
- Setup: 3 runs, leave-one-question-out, bootstrap, paired comparisons, graded labels.
- Headline table: A0 / A1 / A6.
- Ablation table A0–A7.
- Category table.
- Original 25, reported separately.
- Stability across runs.
- Cost and latency.
- Robustness: 10-fold cross-validation grouped by family (Hanieh). *Pending.*
- Held-out test (43 questions): one fit on all dev data, applied once. *Pending, after release.*
- Judge reliability: spot check of 20 verdicts.

## 6. Limitations and trade-offs (½ page)
- Source: `docs/step3/design.md` §7
- Coverage vs. risk.
- The gate cannot fix wrong answers or ambiguous questions.
- Question families, in-sample τ, pooled training.
- Judge noise; small data.

## 7. Reflection (½ page)
- What worked, what didn't (e.g. Platt scaling gives low ECE but no ranking).
- What we would do next (a clarify branch).
- What we learned about evaluating LLM systems.

## 8. Individual contributions
- Use the Owners table in `README.md` and keep it up to date until submission.

## 9. AI tool use statement
- Source: `docs/ai_use_log.md`
- Which tools, for which parts, and how we checked the output.

## Appendix
- Links to the notebooks (`notebooks/00`–`02`).
- The full decision traces we cite.
- Feature list.
- The judge-check rubric.
