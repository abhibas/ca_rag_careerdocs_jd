# Work order: step 5 (M2 start: scoring the search, and Row 1 keyword search)
Spec: docs/SPEC.md v0.7, section 9, step 5, and section 7 (search rows). Model suggestion: **Sonnet, medium effort** (this is where search is measured). No model or embedding calls expected; `build_index.py` is **not** run.

## Goal
1. Freeze the two model-read pages so every search row runs on identical chunks (D29).
2. Build `retrieval_scores` (recall and precision) in `pipeline/score_search.py`: the harness needs it for every row, and it is still a placeholder (spec gap, decided by the PM: build it here).
3. Record Row 1: keyword search (plain Python BM25) on the same chunks, the 13 Set A questions and top-4, scored with `retrieval_scores`, in `docs/search_rows.md` (D32). Rows 2 and 3 go to `results.csv` later through `run_eval.py`.

## Context-first opening
Say why this matters (if search misses the passage, no prompt can fix the answer, so we measure search before answers), the concepts in plain words (recall, precision, top-k, BM25 and why it is a keyword method, why identical chunks across rows), a numbered plan, the cost (0 model calls expected), what you cannot see. End "Plan ready: say yes." Wait.

## Do, in order
1. Local tag `pre-5`. Run `python checks/check_milestone_1.py` (expect 5 of 5) and `python checks/check_milestone_2.py` (record the before lines; failures expected).
2. **Freeze (D29):** in `read_page_with_model` (pipeline/parse.py only) save each page's text in `page_cache/` under a name with the file name, page number and the first 8 characters of the PDF's SHA-256, plus a version tag for the instruction (for example `v1`); reuse it when it exists, otherwise call the model once and save. Strip a table header row whose cells are all empty (and its separator) before saving. Keep the one extra repeated sentence on page 2 (note it in the log; do not hand-edit). Create the cache with the existing two calls only (cap: 4 calls, 0.01 USD, ask before more). Show that a second run makes 0 calls and returns identical text (compare hashes). `page_cache/` is committed (text of public documents); say so before committing.
3. **retrieval_scores:** for one question, a found chunk is relevant when its source equals an expected source and the expected page lies between the chunk's `first_page` and `last_page`. Recall = expected places found / expected places. Precision = relevant chunks / chunks returned; 0 if nothing is returned. A question with no expected sources returns `(None, None)`. Unit test it on made-up chunks and expected lists (including a chunk covering pages 2 to 3, an empty result, no expected sources). Do not touch `checks/`.
4. **Row 1, `tools/keyword_row.py`** (sidecar; plain Python, standard library, no network): build chunks the way `build_index.py` does (read, model-read pages from the cache, `clean_pages`, `chunk_pages`), rank them with BM25 (k1 = 1.5, b = 0.75; lowercase, split on non-letters and digits; say so), take the top 4 for each of the 13 questions in `questions.csv`, score with `retrieval_scores`. It must not call the model, Pinecone or `run_eval.py`.
5. **Record Row 1 in `docs/search_rows.md`** (create): settings (chunk_size, top_k, chunk count), the table per question (id, kind from the notes column, expected sources, found sources, recall, precision), a per-kind summary (exact, reworded, table, table across the break, conflict, partial; unanswerable rows listed as n/a), the overall average, and the **duplicate share**: for each question, how many of the 4 slots hold text identical to another slot (D26). A one-question gap is a tie; say so. One sentence on what the row shows. No claim about meaning search yet.
6. Run both checks again. Expected: `check_milestone_1` 5 of 5; `check_milestone_2` still failing on the meaning search and improved search lines (steps 6 and 7). Anything else new failing: stop and report.
7. Working log, HANDOFF. Commit only after the owner says yes (explicit paths).

## Files you may touch
`pipeline/parse.py` (the page cache only), `pipeline/score_search.py` (`retrieval_scores` only), `tools/keyword_row.py` (new), `page_cache/` (new), `docs/search_rows.md` (new), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md` (after the explain-back), `docs/REVIEW_QUESTIONS.md` (keep the 7-column format; write a `|` inside a cell as `\|`; Source column = engineer chat). Throwaway scripts stay uncommitted.

## Acceptance (all must hold)
- Page cache: second run makes 0 model calls and returns identical text; `check_milestone_1` still 5 of 5.
- `retrieval_scores` returns the right values on the made-up cases.
- Row 1 is in `docs/search_rows.md` with per-question and per-kind tables and the duplicate share; every number can be reproduced by running `python tools/keyword_row.py`.
- Model calls at most 2 (cache creation), under 0.01 USD; `build_index.py` not run; Pinecone untouched.
- No change to helpers/, checks/, `settings.toml`, documents, the spec, `search_mode`.

## Explain this back
What can keyword search do that meaning cannot?

## Out of scope
Embeddings, building the index, meaning or hybrid search (steps 6 and 7), the answer prompt, results.csv rows, any push.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 6.
