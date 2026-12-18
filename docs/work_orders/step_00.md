# Work order: step 0 (repo basics and practice baseline)
Spec: docs/SPEC.md v0.6, section 9, step 0. Model suggestion: Sonnet, low effort.

## Goal
The repo runs, the owner's keys work and stay out of git, the process files exist, and one practice row proves the pipeline runs end to end on the starter's sample documents. Nothing is built yet.

## Before you touch anything (context-first opening)
Read `CLAUDE.md`, then `docs/SPEC.md`, then the template `README.md`. Open with why step 0 matters, the concepts (what `.env` is and why keys stay out of code; what a dev container is; what a practice row is), and a numbered plan. Say what you could not see. Wait for yes.

## Do, in order
1. Confirm this folder is the repo (`git remote -v`, `git status --short`) and that `docs/SPEC.md`, the docs files and `docs/work_orders/` are present. Report anything missing.
2. Check the environment the way the template README says (dev container). Tell the owner, in plain numbered steps with each command in its own code block, what they need to do to open the repo in it. Do not install anything outside it.
3. Keys: the owner runs `python setup_check.py` and types the model key and the Pinecone key themselves. You never see them. Then confirm `.env` is ignored (`git check-ignore -v .env`) and not in `git status`.
4. Add `tools/leak_terms.local` to `.gitignore` (show the diff first). Do not open or print that file.
5. Add today's first entry to `docs/working_log.md` and fill the first state in `docs/HANDOFF.md`.
6. Practice baseline: say first how many model and embedding calls it will make and the rough cost, and wait for yes. Then run `python run_eval.py --label "practice-baseline"` on the starter's sample set only. Record the row. It is never reported.
7. Create a local tag `pre-0` before any file change; commit only after the owner says yes (explicit paths, plain message).

## Files you may touch
`.gitignore`, `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md`, and the files `run_eval.py` writes (`results.csv`, `runs/`). Nothing else.

## Acceptance
- `python setup_check.py` passes for both services.
- `.env` is ignored and absent from `git status`.
- One `practice-baseline` row exists in `results.csv`.
- Working log and handoff have dated entries.

## Explain this back
Why are keys in `.env` and not in code?

## Out of scope
Any pipeline code; copying the persona documents or questions (that is step G); the leak check (step 1); editing the spec, `helpers/`, `checks/`, `run_eval.py`; any push; reading outside this repo.

## Stop point
After the report (CLAUDE.md format, with the Code path row) and the explain-back question. Do not start step 1. Wait for the owner.
