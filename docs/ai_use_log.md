# AI tool use log

The final report requires this: which tools we used, for which parts, what was tool-assisted, and how we checked it.

Each person lists their own tools. Be specific and honest: the statement is graded on transparency, not on how little AI we used.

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
| Nov–Dec | Divya | Claude (Anthropic, Claude.ai) | Code review assistance | Manually verified; ran end to end in Colab |
| Nov–Dec | Divya | Claude (Anthropic, Claude.ai) | Review of wording and clarity in documentation and reports | Content and every number manually verified against the result files |
| Dec | Divya | Claude (Anthropic, Claude.ai) | Checking consistency between results, report and repository | Manually verified against the source files |
| Nov | Hanieh | Claude (Anthropic, Claude.ai) | Helper code for spreadsheet formulas | Manually verified and tested |
| Nov | Hanieh | Claude (Anthropic, Claude.ai) | LaTeX formatting assistance | Results checked and peer-reviewed |
| Nov–Dec | Hanieh | Claude (Anthropic, Claude.ai) | Code review assistance | Manually verified against source code |
| Dec | Hanieh | Claude (Anthropic, Claude.ai), Canva | Presentation formatting and wording assistance | Content and results manually verified |
| Nov–Dec | Faranak | OpenAI ChatGPT (GPT-6) | Understanding the judge-check task, evaluation criteria, Google Sheets/GitHub workflow, and report review | Checked the instructions and file entries manually; made my final evaluation judgments independently |
