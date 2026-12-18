Engineer report, Project 2, step 7 (hybrid search, Row 3) done.

Result: `search_improved` built (10 candidates from the meaning list and from Row 1b's keyword list, merged by reciprocal rank fusion, constant 60, no text de-duplication). `row3-hybrid`: recall 0.73, precision 0.18, phrase_match 0.73 (8 of 11 right pages). Row 2 was 7 of 11 (wobble 7, 7, 6), so the gap is one question: a tie. Rows 1 and 1b are 6 of 11. check_milestone_1 and check_milestone_2: 5 of 5. Leak checks clean.

Findings for the PM:
1. Hybrid gained A02 against Row 2 and lost nothing; A03 and A08 stayed found. Advisory phrase-in-chunk: 9 of 11 (Rows 1, 1b, 2: 8). A07 and P01 are real misses in every row.
2. Hybrid is not proven better than meaning search; the cost is one extra keyword query per question (no model call) and about 15 lines of code.
3. Embedding calls were 41, over the cap of 30 (13 eval, 13 phrase tool, the rest from three runs of check_milestone_2). Chat calls 13 (cap 20); cost about 0.0003 USD; one eval run. No Pinecone writes.
4. `tools/phrase_in_chunk.py` gained `--row3` (Row 3 only, 13 embeddings) so Rows 1, 1b, 2 were not re-run; the default mode is unchanged. This was run for the first time this step and works.
5. The stub docstring says "each chunk only once"; I read it as one slot per chunk id (a chunk in both lists adds its two scores) and kept text-identical chunks apart, as D40 says.

Learning note
1. Looked at: the step 7 work order, retrieve.py, the Row 2 and Row 3 run files, the leak checks. Could not see which provider served each embedding call.
2. Built: search that asks both searches, gives each chunk points by its place in each list, adds the points, and keeps the top 4.
3. **Code path:** `run_eval.py` -> `retrieve.search` (mode "improved") -> `search_improved` -> `search_by_meaning` (-> `embed.embed` -> `store.search_by_meaning`) and `pinecone_calls.search_by_keyword` -> fused by rank. Open `pipeline/retrieve.py` first.
4. Concept: rank fusion. Trade-off: it uses only positions, so it throws away how strong each match was.
5. Fails when both lists are wrong the same way (A07, P01), or when a good chunk sits below rank 10 in both. Check: `docs/search_rows.md`, Row 3 table.
6. Terms: rank (place in a list); reciprocal rank fusion (add 1/(60+rank) per list); candidate (a chunk fetched before the merge). Said in a team: "we fuse the two result lists by rank".
7. Not verified: why Row 2 wobbles; whether hybrid wins on a bigger question set; the answers' quality (step 8).

Explain-back: Why merge the two lists by rank and not by score?
