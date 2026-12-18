# Work order: step 3 (M1b: chunk_pages)
Spec: docs/SPEC.md v0.7, section 9, step 3. Class brief: Milestone 1, chunking (paragraphs and tables whole, page recorded, first and last page). Model suggestion: Sonnet, low effort. No model or embedding calls.

## Goal
`chunk_pages` in `pipeline/chunk.py` cuts the cleaned pages into chunks that start and end at natural boundaries, keep a table whole (even across a page break), and record the first and last page, so an answer can cite where it came from.

## Context-first opening
Say why this matters (search and answers work on chunks: a cut sentence or a split table loses the fact), the concepts in plain words (chunk, chunk size as an aim not a limit, boundary, overlap, why chunk size is a trade-off), a numbered plan, what you cannot see. End "Plan ready: say yes." Wait.

## Do, in order
1. Local tag `pre-3`. Run `python checks/check_milestone_1.py` and record the "before" lines.
2. Open `pipeline/chunk.py`, `helpers/shapes.py` (`Chunk`, `Page`) and the made-up rules in `checks/check_milestone_1.py`. Explain what the check tests (ids unique; first_page and last_page right; no chunk far over chunk_size unless it holds a table; every chunk ends in `.` or `|`; every table row sits in a chunk that also has the header row; a table that runs onto page 2 has last_page 2).
3. Build `chunk_pages` (plain Python). Rules, kept simple and explainable: cut only at the end of a paragraph or sentence; aim for `chunk_size` characters, not a hard limit; a run of lines starting with `|` is one table and is never split; if a page starts with table rows, they continue the table from the previous page of the same file and stay in that chunk (last_page becomes the later page); chunk ids unique. Do not overlap chunks and do not drop text.
4. Real documents are different from the made-up ones: plain extraction has few blank lines and marks no tables with `|` (the three PDFs with a table print rows as plain lines). Handle "no blank lines" by cutting at sentence ends, and report what you did. Do not change `settings.toml` and do not edit the documents.
5. Report on the 28 real documents (no model calls): number of chunks; size distribution (min, median, max); chunks that end mid-sentence (expect 0); and for each Set A question with an expected phrase and a cited page, whether the phrase is inside a chunk whose pages include the cited page (expect all 11). Also report A05 (`pricing_test_report.pdf` pages 2 and 3): are its table rows in one chunk? Expected: NOT yet, because plain extraction marks no table; step 4 will read those pages with the model. Say so plainly; do not try to fix it here.
6. Duplicates (measure only, D26): count chunks whose text is identical to another chunk's text (within a document and across documents) and list the five most repeated, as file and first 8 words. Our documents repeat body paragraphs on several pages; this may fill search slots later. Do not remove or merge them.
7. Run `python checks/check_milestone_1.py`. Expected: the `chunk_pages` line now passes; `read_page_with_model` and `pages_to_read_with_model` still fail (step 4). Any other new failure: stop and report.
8. Working log, HANDOFF. Commit only after the owner says yes (explicit paths).

## Files you may touch
`pipeline/chunk.py` (`chunk_pages` only), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md`. A throwaway report script stays uncommitted.

## Acceptance (all must hold)
- The `chunk_pages` line of `check_milestone_1` passes; before and after lines are recorded.
- Real documents: 0 chunks end mid-sentence; all 11 expected phrases sit in a chunk covering their cited page; no text is lost (total characters before and after match, apart from the whitespace you trim).
- A05's state is reported honestly (not whole until step 4); the duplicate count is reported.
- No change to parse.py, helpers/, checks/, settings.toml, the documents, or the spec.

## Explain this back
Why is chunk size a trade-off? One sentence.

## Out of scope
Reading a page with a model (step 4), embeddings, any index build, any model call, dedupe, any push.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 4.
