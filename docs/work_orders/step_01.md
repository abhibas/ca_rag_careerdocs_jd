# Work order: step 1 (leak check)
Spec: docs/SPEC.md v0.7, section 9, step 1. Requirements: docs/leak_check_requirements.md. Model suggestion: Sonnet, low effort.

## Goal
`tools/leak_check.py` exists, passes on the repo as it is, and fails on a planted bad file. It is the gate before the first push and every push after.

## Context-first opening
Open with why this matters (the repo is public; results.csv and runs/ are committed by design), the concepts in plain words (a gate check; a planted failure; why a check can pass silently), and a numbered plan. Say what you could not see. Wait for yes.

## Do, in order
1. Local tag `pre-1`. Read `docs/leak_check_requirements.md` and `.gitignore`.
2. Write `tools/leak_check.py` (plain Python, standard library plus a PDF reader already in requirements.txt). Rules 1, 2, 3, 5 and 7 as written. Never print a matched term or secret; print rule, file and line only.
3. Rule 4 (allowed content): enforce the six columns of any question file now. The 28 document names and the 13 rows need `tools/expected_documents.txt` and the real question file, which arrive at step G. Until `tools/expected_documents.txt` exists, print `RULE 4 NOT ENFORCED YET: expected_documents.txt missing` and still exit zero. When the file exists, enforce fully. Step G's acceptance needs a run with no NOT ENFORCED line.
4. Add `runs/model_calls.csv` to the scan (it holds provider names only; it must not hold private terms).
5. Test the check: temporary terms file with a dummy term, a planted file with the term and a fake key. The check must fail on the planted file and pass on the repo. Remove the planted file. Never commit it.
6. Report. Commit only after the owner says yes (explicit paths).

## Files you may touch
`tools/leak_check.py`, `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md`. A temporary planted file, removed after the test.

## Acceptance
- Passes on the repo, with the visible NOT ENFORCED YET line for rule 4.
- Fails (non-zero, rule and file named, no secret printed) on the planted file.
- A missing or empty `tools/leak_terms.local` makes it fail.

## Explain this back
Why test the check itself?

## Out of scope
Copying documents or questions (step G); any push; editing helpers/, checks/, the spec.

## Stop point
After the report (with the Code path row) and the explain-back question. Do not start step G or 2.
