# Work order: step 6 (M2a: embed, store, meaning search, Row 2)
Spec: docs/SPEC.md v0.7, section 9, step 6, and section 7. Model suggestion: **Sonnet, medium effort** (first paid embedding run). Decisions: D33 (advisory answer-in-chunk), D34 (Row 1b).

## Goal
1. Build `search_by_meaning` in `pipeline/retrieve.py` (embed the question, ask the store for the k nearest chunks).
2. Build the index once with `build_index.py`, set `search_mode = "meaning"`, and record Row 2 with `run_eval.py` (results.csv).
3. Add two sidecar measures so rows compare fairly: Row 1b (Pinecone keyword search alone, D34) and the advisory answer-in-chunk count (D33). Both in `docs/search_rows.md`.

## Context-first opening
Say why (meaning search is the class's "before"; it has to beat the 0.55 recall of Row 1 or tie it), the concepts in plain words (embedding, vector, cosine similarity, index, why the question must use the same embedding model as the chunks), the numbered plan, the **size and cost table below**, what you cannot see. End "Plan ready: say yes." Wait.

## Size, cost and writes (state these to the owner and wait for yes BEFORE running build_index.py)
- Chunks: 78 (from the frozen page cache; 0 model-read calls expected).
- Embedding calls for the index: 2 (batch size 64: 64 + 14), about 10,000 tokens, about 0.0001 USD.
- Pinecone writes: `replace_index` **deletes the index named in `.env` (PINECONE_INDEX) if it exists, creates a new one, upserts 78 records once**. Before running, say the index name (name only, never a key) and ask the owner to confirm it holds nothing they need (the starter's 56 sample chunks are expected). One build only.
- Row 2 run: 13 question embeddings + 13 answer calls with the starter prompt, about 0.001 USD.
- check_milestone_2: a handful of embedding calls.
- **Caps for the whole step:** 2 index embedding calls, at most 45 embedding calls in total, at most 30 chat calls, under 0.02 USD. One `build_index.py` run and one `run_eval.py` run; ask before a second of either. Confirm with `runs/model_calls.csv` and the printed usage.

## Do, in order
1. Local tag `pre-6`. Run `check_milestone_1` (expect 5 of 5) and `check_milestone_2` (record before lines).
2. Fill the `search_by_meaning` placeholder in `pipeline/retrieve.py` only: `pipeline.embed.embed([question])[0]`, then `store.search_by_meaning(vector, k)`. Do not edit `embed.py`, `store.py` or `helpers/`. Show the code and explain it line by line before running.
3. Ask the owner's yes on the size, cost and index-name table above. Then run `python build_index.py` once. Report: chunks stored, vector length, tokens, cost, seconds, the embed model name.
4. Set `search_mode = "meaning"` in `settings.toml` (that line only). Run `check_milestone_2`. Expected: the meaning-search lines pass; the improved-search line still fails (step 7). Anything else new failing: stop and report.
5. Run `python run_eval.py --label "row2-meaning"` once. Then `python tools/leak_check.py` (results.csv and runs/ are scanned).
6. **Row 1b:** `tools/keyword_row_pinecone.py` calls `pinecone_calls.search_by_keyword(question, 4)` for the 13 Set A questions, scores with `retrieval_scores`, 0 model calls.
7. **Advisory answer-in-chunk:** `tools/answer_in_chunk.py`: for each answerable question, does any top-4 chunk contain `expected_phrase` (exact text, as the class check uses it)? Report for Row 1 (reuse `tools/keyword_row.py` ranking), Row 1b and Row 2. Label it advisory in the file and in `docs/search_rows.md`. A question with no phrase is n/a.
8. Record in `docs/search_rows.md`: a Row 2 section and a Row 1b section in the Row 1 format (per question, per kind, duplicate slots, summary); then one comparison table: question by question, Row 1, Row 1b, Row 2 (recall by page, and answer-in-chunk yes/no). Say plainly: a one-question gap is a tie. For each question Row 2 missed, say in one line whether the answer phrase is in a retrieved chunk (page credit was wrong) or not in any (real miss). Report the share of duplicate slots in the top 4 (D26). No claim about hybrid.
9. Working log, HANDOFF (state and next step), REVIEW_QUESTIONS (7-column format, `|` as `\|`, Asked in = engineer chat). LEARNING after the explain-back. Commit only after the owner says yes (explicit paths).

## Files you may touch
`pipeline/retrieve.py` (`search_by_meaning` only), `settings.toml` (`search_mode` line only), `tools/keyword_row_pinecone.py` and `tools/answer_in_chunk.py` (new), `docs/search_rows.md`, `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md`, `docs/REVIEW_QUESTIONS.md`, `results.csv` and `runs/` (written by `run_eval.py`).

## Acceptance (all must hold)
- `build_index.py` ran once: 78 chunks stored, vector length and embed model reported.
- `check_milestone_2`: meaning-search lines pass; only the improved-search line fails; `check_milestone_1` still 5 of 5.
- results.csv has one `row2-meaning` row; its recall and precision match the Row 2 table in `docs/search_rows.md`.
- Row 1b and the answer-in-chunk count recorded; Row 1, 1b and 2 compared question by question.
- Calls and cost within the caps; leak check clean; no change to helpers/, checks/, embed.py, store.py, documents, spec.

## Explain this back
What is an embedding, in your words?

## Out of scope
Hybrid and any improvement (step 7), the answer prompt (step 8), changing chunking, a second build, any push.

## Stop point
After the report (Code path row) and the explain-back. Do not start step 7.


## Update 2026-12-18 (PM, chat 04): push failed (403), the plan is approved, low-effort guardrails
- **Push.** GitHub answered 403 "denied to abhibas": the engineer's sandbox is signed in as the owner's account but its token has no write permission (read works, write does not). The engineer does not push and does not try other credentials or routes. The owner pushes `d549110:main` from their own Terminal (D37). After the owner says it is done, run `git ls-remote origin main` (read only) and check it shows d549110. Then log "M1 pushed by the owner" in the working log and HANDOFF. Part 0 of the go block is closed otherwise.
- **`.env` is never opened, grepped or listed.** The slip (a `grep` on `.env`) is noted; no value was shown. Get the index name from the owner: the owner opens their own `.env`, reads out the PINECONE_INDEX name only (never a key), and says whether it holds anything they need. `build_index.py` deletes whatever index that name points to. If the name is not `document-assistant`, say so before running.
- **Plan approved as written** (steps 1 to 9, the size and cost table, the caps), with one change: the owner runs this step on **Sonnet, low effort** (token budget). Steps 1 and 2 go now. Ask separately for the owner's yes before `build_index.py`.
- **Low-effort guardrails.** Keep replies short. After any error: say the error in one line, try one fix, and if the same kind of error comes back, stop and report; no loops. Never run `build_index.py` or `run_eval.py` a second time without asking (a failed build can leave the index deleted: report that, do not retry on your own). If a count looks wrong (not 78 chunks, vector length odd, cost over the caps), stop and report before going on. If you run out of room in this chat, update HANDOFF with exactly where you stopped.

## Update 2 2026-12-18 (PM, chat 04): the push is deferred
The owner's own Terminal also got 403, so the cause is the owner's GitHub login or token for this repo, not the sandbox. The owner will fix it later (D37). Do NOT push, do not ask about pushing, and skip the `ls-remote` check. Work stays local; commits and tags as usual. Continue with step 6 as above.
