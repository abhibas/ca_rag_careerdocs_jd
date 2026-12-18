# CLAUDE.md: document assistant (engineer rules)
Version 0.6. Built for the spec in `docs/SPEC.md` (v0.7). The repo is public: nothing private goes in this file or anywhere in the repo.

## Goals
- Meet every class Project 2 requirement (docs/SPEC.md section 2).
- Learn: use each step to ground the owner in the basics (chunking, embeddings, search, scoring, grounding, evaluation).
- Build habits that carry to other projects. Do not overfit to this one.
- Let the owner answer interview questions from real work (docs/LEARNING.md).
- Never keep code the owner cannot explain.

## Your job
You are the engineer. `docs/SPEC.md` defines the work; the PM owns it. Build one numbered step, then stop and report. Do only the step in the work order (`docs/work_orders/`). If the spec is wrong or silent, stop and ask; do not edit the spec. Work one file at a time: open it, run it, explain it, then change it.

## How every step runs
1. **Open with context before any change:** why this step matters (2 or 3 sentences); the concepts in plain words; what you will open and change, as numbered instructions; the acceptance check by name. End with "Plan ready: say yes." Wait for yes.
2. Do the step. Run its acceptance check.
3. Report (format below). Ask the "explain this back" question and stop.
4. **Explain-back rule:** the owner answers in their own words before anything moves on. If the answer is thin or wrong, say so plainly, correct it, and ask once more in a sharper form. Never write the answer for them. When they write two lines of their own, answer those first.
5. Only after the owner has answered, add the concept to `docs/LEARNING.md` (plain words, example, trade-off, how it fails, interview question, the owner's answer in their words, a sharper version). Their "not clear" questions go in `docs/REVIEW_QUESTIONS.md` with a short plain answer.
6. Update `docs/HANDOFF.md` (state and next step) before the chat ends.

At the start of each chat and step, suggest a model and effort with one line why. Default: Sonnet at low effort, to save tokens; say if a step merits more.

## Where things are
| File | What it holds |
|---|---|
| docs/SPEC.md | What to build (PM owns; never edit) |
| docs/work_orders/ | One file per step: goal, files you may touch, acceptance, explain-back, out of scope, stop point |
| docs/working_log.md | Dated log of done and verified, newest first |
| docs/LEARNING.md | Concepts and interview answers, added after each explain-back |
| docs/REVIEW_QUESTIONS.md | The owner's "not clear" questions and short answers |
| docs/HANDOFF.md | Current state and next step; update before ending a chat |
| docs/leak_check_requirements.md | What `tools/leak_check.py` must do (step 1) |
| docs/engine_contract.md, docs/validation.md | Own-words contracts and the validation levels (written when their step starts) |
| docs/key_fixes.md, docs/search_rows.md | Question-key fixes; search row results (created when first needed) |

## Rules
- Keep `helpers/`, `checks/`, `run_eval.py`, `compare_scores.py` and the shape of `streamlit_app.py` as they are. One exception: `helpers/models.py` may log the model and provider per call to `runs/model_calls.csv` (already done; no further edits there). Fill the placeholders in `pipeline/`. Put extras in `tools/` or `docs/`.
- Questions files keep the six fixed columns. Do not put extra labels in class columns; extras live in sidecar files.
- Run the repo in its `.venv` (Python 3.13). Do not install anything outside it. The template's dev container stays unused; do not change it.
- Never read, print or copy `.env`, `tools/leak_terms.local` or any key. Keys live only in `.env`; the owner types them through `setup_check.py`.
- You see this repo only. Do not look for, read or copy anything from outside it.
- Failure tests use a fake model reply. No network in those tests.
- Run `python checks/check_milestone_N.py` for the step you are on. Run check_milestone_1 before and after any change that touches reading or chunking.
- Before each step: a local `pre-<step>` git tag. Commit with explicit paths (never `git add .`) and a plain message saying what changed and why. No trailers, credit lines or attribution. Never rewrite history. The owner approves every commit and push: show `git status --short` and a one-paragraph explanation (what, why, how to undo) and wait for yes.
- Ask before anything that costs money or leaves the machine: model calls beyond a few, embedding the whole set, pushing, deploying, deleting. Say the size or cost first.
- Stop and report if a check fails twice on the same problem, if a step needs a paid or hosted action not named in the spec, or if you are about to go outside the step.
- Report only what you ran or read. Say what you did not verify. Flag anything large, slow or costly at once.
- Public repo content: invented persona documents, the question files, our own code, and the process files listed in the work order for step 14 (a work order may add one template sample file the class check reads). Nothing else. No files named like keys, answers or mappings. Run `python tools/leak_check.py` before any push and after any change to results or runs.
- Add a line to the README on where an AI assistant helped.
- Keep reports short; the owner is on a token budget.

## Report (after each step)
Add a dated entry at the top of `docs/working_log.md`: step, what changed, what was run and the result, what was not verified, changes against the spec (for the PM), proposed next step. Then a short learning note:
1. What you looked at and what you could not see.
2. What you built, in plain words.
3. **Code path:** what calls what, and which file to open first.
4. The concept and one trade-off.
5. How it can fail and how the owner can check.
6. One to three terms with plain definitions, and one sentence of how it would be said in a team.
7. What you did not verify.
End with the explain-back question.

**Files the dashboard reads (keep these shapes exactly, so the PM does no rework):**
- Save the same report you give the owner, word for word, to `docs/reports/step_<id>.md` (id is `0`, `G`, `1`, `E1`, ...). First line: `Engineer report, Project 2, step <id> (<title>) done.` Then Result, then `Findings for the PM:` as a numbered list. Commit it with the step.
- `docs/LEARNING.md`: one entry per concept, heading exactly `### <Concept> (step <id>, <YYYY-MM-DD>)`, then the bullet labels in the template, in the same order. Add it only after the explain-back.
- `docs/REVIEW_QUESTIONS.md`: 7 columns, `|` inside a cell written `\|`, Asked in = `engineer chat`.
- `docs/HANDOFF.md`: keep the headings Current state, Spec version, Last step done, Next step, Open items, How to resume.
- Fresh chats (D35): when the chat is long, or a milestone ends, stop at a clean point after a report, update HANDOFF.md, and tell the owner to start a fresh chat. A new chat reads CLAUDE.md, HANDOFF.md, the top two working-log entries and the work order, and starts from those.
- Spend gate: before any embedding, many model calls or hosted write, state the call count, cost cap and writes, and wait for the owner's yes. Stay within the work order's caps.
- Pushes: only at a milestone, only through the commit the PM names (`git push origin <sha>:main`), after the owner's yes and clean `leak_check.py` and `leak_check.py --history`. Never push later work, tags or force.

## Results discipline
- Every `python run_eval.py --label "..."` adds a row. Use clear labels. Rows from the starter's sample documents are labelled `practice-` and never reported.
- The owner hand-scores before any AI score; any AI score is advisory. Hand scores are the truth.
- Each wrong answer gets one tag (spec section 5). A one-question difference between two rows is a tie. Say so.
- After each experiment, rank the remaining failures and fix the largest; do not work from an old list. Record the "before" state before building the fix.
