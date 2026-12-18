# Work order: step 7 (M2b: hybrid search, Row 3)
Spec: docs/SPEC.md v0.7, section 7 and section 9, step 7. Model: **Sonnet, low effort** (owner's token budget; one small function). Decisions: D34 (keyword half = Row 1b), D39 (Row 2 is the first run, wobble 7, 7, 6), D40 (no de-duplication, phrase count advisory), D38 (the phrase tool is `tools/phrase_in_chunk.py`).

## Goal
Build `search_improved` in `pipeline/retrieve.py` (hybrid): take the meaning list (`search_by_meaning`) and the keyword list (the harness `search_by_keyword`, as Row 1b), and merge them **by rank** into one top-k. Set `search_mode = "improved"`, run `run_eval.py --label "row3-hybrid"` once, and compare four rows: 1, 1b, 2, 3.

## Context-first opening
Say why (this is the class's "after"; hybrid is only worth it if it beats meaning by more than the noise), the concepts in plain words (rank, reciprocal rank fusion: each chunk scores 1 / (60 + its rank) in each list, scores add; why rank and not raw score: the two searches use different score scales), the numbered plan, the size and cost table below, what you cannot see. End "Plan ready: say yes." Wait.

## Size, cost, writes (state to the owner; wait for yes before running the eval)
- Pinecone writes: **none**. Do not run `build_index.py`.
- Embedding calls: 13 question embeddings for the Row 3 run + a handful for `check_milestone_2`. **Cap 30 embedding calls, 20 chat calls, under 0.01 USD.** One `run_eval.py` run; ask before a second.
- Keyword half costs no model calls.

## Do, in order
1. Tag `pre-7`. Run `check_milestone_1` (expect 5 of 5) and `check_milestone_2` (expect 4 of 5; only `search_improved` fails).
2. Fill `search_improved` in `pipeline/retrieve.py` only. Fetch more candidates from each list than k (for example 10 each), merge by rank (formula above, constant 60), return the top k in the same shape as the other searches. Show the code and explain it line by line before running.
3. Set `search_mode = "improved"` (that line only). Run `check_milestone_2`: expect 5 of 5 and `check_milestone_1` still 5 of 5. Anything else new failing: stop and report.
4. Ask the owner's yes (cost table). Run `python run_eval.py --label "row3-hybrid"` once, then `python tools/leak_check.py` and `python tools/leak_check.py --history`.
5. Record in `docs/search_rows.md`: a Row 3 section in the Row 1 format (per question, per kind, duplicate slots in the top 4, summary) and a four-row comparison table (Rows 1, 1b, 2, 3: recall by page and phrase-in-chunk yes/no per question). Plain words: a one-question gap, including against Row 2's 7, 7, 6 range, is a tie. Which questions hybrid gained or lost against Row 2 (expect A02, A03, A08 to be the ones that move), and one sentence on why it moved or not. State that A07 and P01 are real misses for every row. Say plainly whether hybrid earns its cost. "Hybrid did not help" is a valid result.
6. Working log, HANDOFF, REVIEW_QUESTIONS (7 columns), `docs/reports/step_7.md` (Code path row; findings numbered). LEARNING after the explain-back. Commit after the owner's yes, explicit paths. Then say: **M2 is complete; push 2 comes from the owner's Terminal** after the PM names the commit, a clean leak check and history scan; start fresh chats.

## Files you may touch
`pipeline/retrieve.py` (`search_improved` only), `settings.toml` (`search_mode` line only), `docs/search_rows.md`, `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md`, `docs/REVIEW_QUESTIONS.md`, `docs/reports/step_7.md`, `results.csv` and `runs/` (written by run_eval).

## Acceptance
- `check_milestone_2` 5 of 5 and `check_milestone_1` 5 of 5.
- `results.csv` has one `row3-hybrid` row whose recall and precision match the Row 3 table.
- Four rows compared question by question; ties called ties; calls and cost inside the caps; leak checks clean; no change to `helpers/`, `checks/`, `embed.py`, `store.py`, documents or the spec.

## Explain this back
Why merge the two lists by rank and not by score?

## Out of scope
A re-ranker, de-duplication (D40), changing chunking, a second index build, the answer prompt (step 8), any push.

## Stop point
After the report and the explain-back. Do not start step 8.
