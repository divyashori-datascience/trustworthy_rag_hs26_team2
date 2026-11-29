# Step 3 runs: diagnostics (29 Nov 2026)

- **Cost:** $11.64 for 3 × (80 + 25) questions plus self-check and grading: 1,818 LLM calls (Opus 4.7 $10.85, Haiku 4.5 $0.80).
- **Failures:** 1 of 315 question runs failed (run3 / dev / G05-021: the reference verifier returned invalid JSON). That question has 2 runs instead of 3. Apart from that there was one pip warning (dependency conflicts with Colab's preinstalled packages, no effect).
- **Actions:** dev 142 answer / 86 abstain / 11 clarify; original 58 answer / 12 abstain / 5 clarify (3 runs).
- **Grades of graded answers** (reference judge prompt, Haiku): 56 correct, 73 partially correct, 42 incorrect.
- **Self-check (G4):** 83 yes, 72 partly, 45 no.
- **Run-to-run agreement of the final action:** 86% of dev questions, 92% of original questions.
- **Gate threshold** chosen inside the folds: 0.12 for 179 of 200 answered rows (0.15 for 18, 0.10 for 3), so it is stable across folds.
- **Strongest features** (standardised logistic-regression coefficients, full model fitted on all graded answers):
  - A6: self-check +0.77, retrieval stability +0.70, answer length −0.67, retrieval mode changed +0.58, generator "no evidence" rounds −0.43, chunk agreement +0.35, hedge phrases −0.25.
  - A7 (no hedge list): retrieval stability +0.90, self-check +0.89, latency −0.54, mode changed +0.50.
- **Caveat on AUROC for A2/A3:** these calibrators carry almost no ranking signal. With leave-one-out folds a weak model's prediction shifts against the held-out label (the left-out question changes the training mean), which pushes AUROC far below 0.5. Their ECE is still valid. For the final report we will also run grouped 10-fold cross-validation, which removes this artefact.
