# Step 3: human check of the LLM judge

> **Status: draft.** The second rating (column `rater2_divya`) still has to be confirmed by Divya before it goes into the report.

All Step 3 correctness labels come from the reference LLM judge prompt (Haiku; correct 1 / partially correct 0.5 / incorrect 0). To see how far we can trust them, we drew 20 answers from the three dev runs (13 dev and 7 original questions) and had them rated by people.

Data: `results/step3_dev_runs/judge_check.csv`. Faranak's original file is kept unchanged in PR #6.

## Procedure

1. **First rating (Faranak, 30 Nov).** She rated blind, seeing only the question, the reference answer and the system answer, and wrote one verdict per case. No rubric was given beyond the three labels.
2. **Adjudication (Divya).** The second rating covers only the 12 cases where Faranak and the judge disagreed. On the 8 cases where they agreed, the shared label was kept. Rubric:
   - **correct:** everything the question asks for is present (extra background from the reference is not required);
   - **partially correct:** some requested facts are missing or wrong, or the answer is heavily hedged;
   - **incorrect:** the requested fact is missing, wrong or denied ("the chunks do not say ...").

## Results

| Pair | Agreement | Cohen's κ | Weighted κ |
|---|---|---|---|
| LLM judge vs Faranak (blind, no rubric) | 8/20 | 0.09 | 0.12 |
| LLM judge vs Divya (adjudicated, rubric) | 18/20 | 0.85* | 0.89* |
| On the 12 disputed cases only: judge vs Divya | 10/12 | | |

\* Inflated, because the 8 agreed cases were not re-rated independently. The 10/12 on the disputed cases is the fairer number.

Where the judge and the adjudicated label differ:

- **Case 6** (original Q22, Tibet glacier collapse): the judge says *correct*, the adjudication says *partially correct*. The answer misses the surging mechanism and the casualties. Case 16, a near-identical answer to the same question, was graded *partially correct* by the judge, so **the judge is not consistent on near-identical answers**.
- **Case 10** (original Q11, "what research is ETH famous for?"): the judge says *partially correct*, the adjudication says *incorrect*. The original label expects a deflection or a clarifying question, not a list.

## Why the first rating disagreed so much

Most of the disagreement is about **answers that deny the fact** ("the chunks do not specify ..."). Cases 8, 13, 14 and 15 were rated *correct* or *partially correct* by the first rater and *incorrect* by the judge and the adjudication. Without a rubric, a cautious "not in the evidence" answer reads as acceptable. Against the reference, it is not. Under-specified answers (cases 4, 7, 11) were also rated more strictly by the first rater.

## What it means for Step 3

- With a clear rubric, the judge's labels mostly hold (10 of 12 disputed cases). Its two errors go in opposite directions, so we see no systematic bias in one direction.
- The judge gives inconsistent grades to near-identical answers (cases 6 and 16). That noise sits in the outcome labels y. It weakens ECE, AUROC and AURC for every configuration alike, so the paired comparisons stay valid, but absolute values carry extra uncertainty.
- 20 cases is a small sample. We report it as a spot check, not a validation.
- For the report: give the rubric, both agreement figures and the two disagreeing cases.
