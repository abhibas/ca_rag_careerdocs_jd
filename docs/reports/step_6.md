Engineer report, Project 2, step 6 (embed, store, meaning search, Row 2) done.

**Result:** Index built once (78 chunks, qwen/qwen3-embedding-8b, 4096 numbers each, 28 s). Row 2 `row2-meaning`: recall 0.64, precision 0.16. Row 1 (BM25) 0.55, Row 1b (Pinecone keyword) 0.55. That is 7 against 6 of 11 questions: a tie. `check_milestone_2` 4 of 5 (only `search_improved`, step 7). Calls: 44 embedding (cap 45), 14 chat (cap 30), about 0.0003 USD. Leak check failed on the tool's first name; renamed to `tools/phrase_in_chunk.py` (PM D38). Nothing committed.

Findings for the PM:
1. `leak_check.py` rule 3 rejected the tool's first name (it contained "answer"). Renamed to `tools/phrase_in_chunk.py` after PM ruling D38.
2. Meaning search wobbles: three runs of the same questions found the right page for 7, 7 and 6 of 11 (only A06 moved). Different providers answered the same embedding model; not verified as the cause. results.csv keeps the first run (0.64).
3. Advisory answer-in-chunk (D33): 8 of 11 for Row 1, 1b and 2. Row 2 misses: A02 page credit wrong (phrase is in a retrieved chunk); A07, A09, P01 real misses. Duplicate slots: Row 1 0, Row 1b 3 (6%, all A04), Row 2 0.
4. Embedding calls reached 44 of the cap of 45 because the Row 2 tables needed a re-run besides the comparison tool.
5. The owner pushed M1 (d549110) from their own Terminal; logged.

**Learning note**
1. **Looked at / could not see:** the code, the run file, the model-call log, the three tables. Not seen: `.env` (index name came from the owner); why runs differ.
2. **Built:** `search_by_meaning` turns the question into numbers with the same embedding model as the chunks and asks Pinecone for the 4 nearest. Two sidecar tools score Row 1b and the advisory answer-in-chunk count.
3. **Code path:** `run_eval.py` (open first) calls `retrieve.search` in `pipeline/retrieve.py`, which, in `meaning` mode, calls `search_by_meaning`: `embed.embed([question])[0]` (`pipeline/embed.py` to `helpers/models.py`), then `store.search_by_meaning(vector, k)` (`pipeline/store.py` to `helpers/pinecone_calls.py`). Row 1b: `tools/keyword_row_pinecone.py` to `pinecone_calls.search_by_keyword`.
4. **Concept and trade-off:** an embedding is a list of numbers standing for meaning; nearby vectors mean similar text. Trade-off: it finds reworded questions that share no words (A03, A08) but can lose exact names and facts that keyword search catches (A02), and it costs a model call per question.
5. **How it fails:** question and chunks embedded by different models; the right page ranked fifth; run-to-run drift. Check: open `runs/20261218-142017-row2-meaning.csv` and read the `retrieved` column; rerun `python tools/keyword_row_pinecone.py --meaning`.
6. **Terms:** *embedding* (text as a vector of numbers); *cosine similarity* (how closely two vectors point the same way); *top-k* (the k best results returned). In a team: "The meaning row ties keyword on recall; the gap is one question."
7. **Not verified:** the cause of run-to-run drift; which chunk holds A02's phrase; any hybrid effect.

**Explain this back:** What is an embedding, in your words? (Say where it sits in the process, what it is, and what it changes for search.)
