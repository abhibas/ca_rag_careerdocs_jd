# Work order: step 4 (M1c: read_page_with_model)
Spec: docs/SPEC.md v0.7, section 9, step 4. Class brief: Milestone 1, one table page read through a model. Model suggestion: Sonnet, low effort. **This is the first step that makes model calls.**

## Call count and cost cap (ask for the owner's yes before the first call)
- Expected: 1 call from `check_milestone_1` (it reads page 1 of the sample parking PDF) plus 2 calls for our pages (`pricing_test_report.pdf#2` and `#3`) = 3 chat calls. Each sends one page image and asks for up to 3,000 tokens back.
- Cap: at most 8 chat calls and 0.05 USD in total (at the prices in settings.toml this is far below the cap). If a call fails, retry each page at most twice. If you would pass the cap, stop and ask.
- No embedding calls, no Pinecone writes: do **not** run `build_index.py` in this step.
- The chat model must accept pictures. If the first call says it does not, stop and tell the owner; the owner switches model with `python setup_check.py --switch` (typing keys themselves).

## Goal
`read_page_with_model` in `pipeline/parse.py` turns a PDF page into its text by showing the page to a model, with every table written as a Markdown table, and `pages_to_read_with_model` in `settings.toml` names the pages that get this treatment.

## Context-first opening
Say why this matters (plain extraction wrapped the table rows of pricing_test_report page 2 over 2 to 4 lines and marks no table, so the chunker cannot know it is a table), the concepts in plain words (a vision model, a Markdown table, why not use the model on every page: cost and speed), the call count and cap above, a numbered plan, what you cannot see. End "Plan ready: say yes." Wait.

## Do, in order
1. Local tag `pre-4`. Run `python checks/check_milestone_1.py` and record the "before" lines (3 of 5 expected; the sample-PDF read line will fail now without making a call because the function is not built).
2. Open `pipeline/parse.py` (`read_page_with_model`: the docstring describes the plan), `helpers/models.py` (`chat`) and note that `runs/model_calls.csv` now logs each call. Explain the flow: draw the page with pypdfium2 and pillow, send the image and an instruction to `models.chat` with `max_tokens=3000`, return the reply text.
3. Build `read_page_with_model` (plain Python). Instruction to the model: all the text on the page as Markdown, every table as a Markdown table with one row per line and `|` between cells, no commentary. Do not touch `clean_pages`, `chunk_pages` or helpers/.
4. After the owner's yes on the cap: run it on `pricing_test_report.pdf` page 2 and page 3 and print both results. Compare to the plain extraction in a short table: rows T01 to T12, were they all kept, any row wrapped across lines (plain) vs one line (model), any value that differs. Report the page 3 result even if its table part is short.
5. Chunk check, no model calls: feed those two model-read page texts into `chunk_pages` (with the other pages of that file as plain text) in a throwaway script and report: is the table (header plus T01 to T12) in one chunk, with first_page 2 and last_page 3? Row T11 must read `Heron bundle (family + annual-first)` with 3,200, +6.8%, Adopted.
6. Set `pages_to_read_with_model = ["pricing_test_report.pdf#2", "pricing_test_report.pdf#3"]` in `settings.toml`.
7. Run `python checks/check_milestone_1.py`. Expected: all 5 pass (this makes the one check call). Anything else: stop and report.
8. Report calls made, tokens and cost (from `runs/model_calls.csv` and `results.csv` columns; say which provider answered). Working log, HANDOFF. Commit only after the owner says yes (explicit paths; `runs/model_calls.csv` is committed by design: say so before committing).

## Files you may touch
`pipeline/parse.py` (`read_page_with_model` only), `settings.toml` (`pages_to_read_with_model` only), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md` (write a `|` inside a cell as `\|`). Throwaway scripts stay uncommitted.

## Acceptance (all must hold)
- `check_milestone_1`: 5 of 5, with the before and after lines recorded.
- The model-read page 2 (and 3) gives Markdown table rows; a comparison with plain extraction is reported; the table is in one chunk covering pages 2 to 3 with all 12 rows.
- Calls and cost reported and under the cap; `build_index.py` not run.
- No change to clean_pages, chunk_pages, helpers/, checks/, the documents or the spec.

## Explain this back
When is reading a page as a picture worth the cost?

## Out of scope
Embeddings, building the index, search, the answer prompt, reading other pages with the model, any push.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 5.
