# AI tool use log

The final report requires this: which tools we used, for which parts, what was tool-assisted, and how we checked it.

Replace every `<tool>` with the real tool name and version. Each person adds their own rows. Be specific and honest: the statement is graded on transparency, not on how little AI we used.

## Inside the system (part of the method, not assistance)

| Component | Model | Role |
|---|---|---|
| Reference system: profiler, evidence analysis, verifier | Haiku (reference setup) | unchanged |
| Reference system: answer generator | Opus (reference setup) | unchanged |
| Step 3 correctness labels | Haiku with the reference LLM judge prompt | outcome y; spot-checked by people (`docs/step3/judge_check.md`) |
| Step 3 self-check feature (G4) | Haiku, one call per answer, no gold answer | input feature |

## Assistance while working

| Date | Who | Tool | Used for | How we checked it |
|---|---|---|---|---|
| Nov | Divya | `<tool>` | Coding help for the setup notebook, audit scripts and the Step 3 package (`src/ours/improvement/`) | Ran it end to end in Colab; compared metrics with a hand calculation on small cases; Hanieh reviewed the PR |
| Nov | Divya | `<tool>` | Drafting and editing documentation (README, audit notes, design doc, handover) | Every number cross-checked against the results files; teammate review |
| Nov | Divya | `<tool>` | Drafting benchmark candidates | Every case validated by hand against the source chunks (Divya 001–005, Hanieh 006–014) |
| Dec | Divya | `<tool>` | Draft of the second rating for the 12 disputed judge-check cases | Each verdict re-read and confirmed or changed by Divya against the rubric |
| | Faranak | | | |
| Nov | Hanieh | Claude (Anthropic, Claude.ai) | Helper code for spreadsheet formulas | Manually verified and tested |
| Nov | Hanieh | Claude (Anthropic, Claude.ai) | LaTeX formatting assistance | Results checked and peer-reviewed |
| Nov–Dec | Hanieh | Claude (Anthropic, Claude.ai) | Code review assistance | Manually verified against source code |
| Dec | Hanieh | Claude (Anthropic, Claude.ai), Canva | Presentation formatting and wording assistance | Content and results manually verified |
| Nov–Dec | Faranak | OpenAI ChatGPT (GPT-6) | Understanding the judge-check task, evaluation criteria, Google Sheets/GitHub workflow, and report review | Checked the instructions and file entries manually; made my final evaluation judgments independently |
| | Hanieh | | | |
