# Work order: step G (the persona documents and questions go in)
Spec: docs/SPEC.md v0.7, section 9, step G. Model suggestion: Sonnet, low effort. Needs no model or embedding calls.

## Goal
The repo holds the 28 persona documents and the 13 class questions, the leak check now enforces every rule (including rule 4), and we know what the class check says about the real documents. Nothing is built yet.

## Already done by the PM (owner's instruction), uncommitted
`documents/` (28 files, names unchanged), `questions.csv` (the 13 class questions), `tools/expected_documents.txt` (the 28 names, one per line). You did not see where they came from, and you do not need to.

## Owner by hand (not you)
Read the 13 questions in `questions.csv` against the documents and confirm each expected answer and page is right (use the persona guide). Report only "confirmed" or a list of questions to fix. Fixes go in `docs/key_fixes.md` with tag `key_wrong`; the PM decides them.

## Context-first opening
Say why this step matters (first real data; the gate meets real content), the concepts (a loader, an expected-list check, a key that can itself be wrong), a numbered plan, what you cannot see. End "Plan ready: say yes." Wait.

## Do, in order
1. Local tag `pre-G`. Show `git status --short`.
2. `tools/leak_check.py`: (a) scan new untracked files that are not ignored, as well as tracked and staged; (b) add exactly one allowed name: `documents/short_answers.txt` (its name contains "answers"); do not widen the list otherwise. Leave the long-token rule as is; if it flags a real document, report rule, file and line and do not relax it yourself.
3. `settings.toml`: set `documents_folder = "documents"` and `questions_file = "questions.csv"`. Remove `sample_questions.csv` (ask first; `git rm`). Keep `sample_documents/parking-permit-regulations.pdf` (D22).
4. Run `python tools/leak_check.py`. Expected: exit 0 and no `NOT ENFORCED YET` line. Any hit: report rule and file only, never the term.
5. Load check, with no model calls: use the starter's own loader (`helpers.reading.find_documents`, `helpers.questions.load_questions`) to report: documents read (expect 28); multi-page PDFs (expect 6); questions loaded (expect 13: 10 answerable, 1 partial, 2 unanswerable); any cited page out of range (expect none). One short table.
6. Run `python checks/check_milestone_1.py`. Report each line pass or fail. Failures on `clean_pages`, `chunk_pages`, `read_page_with_model` are expected now (not built). Anything else failing: stop and report.
7. Working log, HANDOFF. Commit only after the owner says yes (explicit paths; the 28 documents may be listed as `documents/`).

## Files you may touch
`tools/leak_check.py`, `settings.toml`, `sample_questions.csv` (remove), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after explain-back), `docs/REVIEW_QUESTIONS.md`, `docs/key_fixes.md` (only if the owner lists fixes).

## Acceptance (all must hold)
- Leak check: exit 0, no NOT ENFORCED line, nothing printed that is a term or secret.
- 28 documents and 13 questions load; no page out of range.
- `check_milestone_1` ran; failures are only the three unbuilt functions.
- Owner has confirmed the 13 keys (or the fixes are logged).
- Settings point to `documents` and `questions.csv`.

## Explain this back
What does a failing check_milestone_1 tell us now?

## Out of scope
`build_index.py`, any model or embedding call, Pinecone writes, editing documents or questions, editing checks/, helpers/ or the spec, any push.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 2.
