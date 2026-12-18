# Work order: step 2 (M1a: clean_pages)
Spec: docs/SPEC.md v0.7, section 9, step 2. Class brief: Milestone 1, clean the pages. Model suggestion: Sonnet, low effort. No model or embedding calls needed.

## Goal
`clean_pages` in `pipeline/parse.py` removes what repeats on every page and is not content (headers, footers, page numbers, a run of one-letter lines from a seal) and keeps everything that is real content, even if it repeats.

## Context-first opening
Say why this matters (search matches words: a repeated header or footer makes every chunk look alike and crowds out the real answer), the concepts in plain words (boilerplate, a repeated line vs repeated content, false positive vs false negative), a numbered plan, what you cannot see. End "Plan ready: say yes." Wait.

## Do, in order
1. Local tag `pre-2`. Run `python checks/check_milestone_1.py` first and record the "before" lines.
2. Open `pipeline/parse.py`, `helpers/shapes.py` (`Page`) and the made-up report in `checks/check_milestone_1.py`. Explain what the check will test (header on every page, page numbers, one-letter lines, and a "Decision: approved" line that appears on two pages and must stay).
3. Build `clean_pages` (plain Python, standard library). Return the same pages, same order, same source and page number; change only `text`. Keep the rule simple and explainable: a line is boilerplate only when it appears at the top or bottom of nearly every page of that document, or matches a page-number pattern, or is part of a long run of single-character lines. Do not touch `read_page_with_model`.
4. Before/after on the real documents (no model calls): for each of the 28 documents, report how many lines were removed and give three examples (file, page, the line as text; no term lists). Our documents repeat a body paragraph several times on a page (for example "Each test ran for at least two full billing cycles..."): that is content, not a header. Report whether your rule leaves it alone. Do not delete body paragraphs.
5. Survival check: for each Set A question with an expected phrase and a cited page, confirm the phrase is still on that page after cleaning. Report any that vanished (expect none; unanswerable and partial rows may have no phrase).
6. Run `python checks/check_milestone_1.py`. Expected: the `clean_pages` line passes; `chunk_pages`, `read_page_with_model` and `pages_to_read_with_model` still fail (steps 3 and 4); the documents line may still fail until step 3. Anything else new failing: stop and report.
7. Working log, HANDOFF. Commit only after the owner says yes (explicit paths).

## Files you may touch
`pipeline/parse.py` (`clean_pages` only), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md`. A throwaway report script may live in `tools/` if the owner agrees; do not commit it unless asked.

## Acceptance (all must hold)
- The `clean_pages` line of `check_milestone_1` passes; before and after lines are recorded.
- Real-document report shows removed lines are headers, footers or page numbers, and body paragraphs stay.
- Every Set A expected phrase is still on its cited page after cleaning.
- No change to `read_page_with_model`, `chunk_pages`, helpers/, checks/, or the spec.

## Explain this back
Why does a repeated footer hurt search?

## Out of scope
Chunking (step 3), reading a page with a model (step 4), any index build, any model call, any push, `settings.toml`.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 3.

## PM note for step 4 (not for you to act on now)
`pages_to_read_with_model` will be set at step 4 to `["pricing_test_report.pdf#2"]`: the PM checked that plain extraction wraps its table rows ("Free month on / annual / 1,200"), which is the case the brief means.
