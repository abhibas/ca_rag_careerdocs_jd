# Project 2 SPEC v0.7: Document-Aware Chat Assistant (RAG)
Date 2026-12-17. Due 2027-01-03. Public copy for the class repo (`docs/SPEC.md`); the PM owns the spec and the engineer does not edit it.
Lenses kept apart: **class** (graded) and **portfolio** (claims only after measured).

## 1. Concept
A chat assistant over a fictional person's career files (persona: **Wren Adalmar**). It answers only from retrieved passages, cites document and page, and declines when the files do not cover the question. Beyond the class: a **validation layer** (named checks tested on planted traps) and **job-posting questions** (Set B). Public repo, invented persona only. The persona is a **development set**: the write-up says class results do not prove the approach generalises.

## 2. Class requirements (all required; due before Session 12 begins: **2027-01-03**)
10 to 30 shareable documents, one PDF with a table; 10 answerable questions with document and page, plus 2 unanswerable; M1 clean, chunk (paragraphs and tables whole, first and last page), one table page read through a model, one sentence on chunk size; M2 meaning search, baseline row, one improvement, second row; M3 answers only from passages, sources, decline, JSON checked by code, 10 answers hand-scored with search or answer tag; M4 code checks, AI judge, agreement with hand scores, two versions compared, one paragraph; README with AI-help line; write-up; results table; questions with answers and pages; link in the showcase channel.

**Map to the class brief** (read from the brief PDF 2026-12-17; milestone start sessions in brackets):
| Brief requirement | Where met | Step |
|---|---|---|
| 10 to 30 shareable documents on a topic you know; one PDF with a table | 28 invented documents, 6 multi-page PDFs with tables; the owner learns the topic from a private guide | G |
| 10 answerable questions with document and page; 2 unanswerable | Set A: 10 answerable, 2 unanswerable, 1 partial; the owner confirms each key against the documents | G |
| M1 Documents [S9]: clean, chunk (paragraphs and tables whole, page recorded), one table page read through a model, one sentence on chunk size | clean_pages, chunk_pages, read_page_with_model | 2, 3, 4 |
| M2 Search [S9]: meaning search; at least 10 questions marked with where the answer is; a row before and a row after one improvement | row 2 (meaning) then row 3 (hybrid); keyword row 1 is our extra | 5, 6, 7 |
| M3 Answers [S10]: answer only from passages, sources, decline, structured reply checked by code, ten answers hand-scored (search or answer) | prompt, JSON reply with verdict tag, read_reply, hand_scores | 8, 9 |
| M4 Evaluation [S11]: code checks, AI scorer, agreement with your scores, two versions compared, one paragraph | code_checks, judge, agreement, comparison | 10 to 13 |
| Submit: repo with code, questions with answers and pages, results table with a row per version, one-page write-up (documents and audience, scores, better version and why, where it still fails, what next); README line on AI help; link posted in #project-showcase | README, WRITEUP.md, results.csv | 14 |
| Optional: live link (how-to in Session 10); going further (limit to one document, follow-ups, past chats) | not planned; decide on the live link after M3 | n/a |
The brief says an improvement that does not raise the score still counts, and that if behind we post what we have: a working assistant with sources, a results table with two rows, one paragraph on which version is better.

## 3. Starter facts (read 2026-12-16)
- Reads .pdf, .txt, .md only. Only PDFs have pages; text and Markdown count as page 1.
- Questions file: six fixed columns (id, question, expected_answer, expected_phrase, sources, notes); one file per run; `file.pdf#3` sources; expected_phrase is an exact string.
- Reply shape: answer text, sources, covered. Judge returns only `supported` and `answers_question`.
- Runs file columns: id, question, expected_answer, answer, said_covered, cited, expected_sources, retrieved, recall, precision, checks, judge, seconds, error. results.csv: one line per run.
- `phrase_match` is computed in `code_checks` (pipeline/score_answers.py). check_milestone_3 requires `went_wrong` to be exactly `search` or `answer`. results.csv and runs/ are committed by design (public).
- `search_mode` accepts `shared_words`, `meaning`, `improved`. The starter's `shared_words` is a crude word count, not BM25.
- Do not edit helpers/, checks/, run_eval.py, compare_scores.py or the shape of streamlit_app.py. One exception (D19): `helpers/models.py` logs the real model and provider per call to `runs/model_calls.csv`; `results.csv` columns are unchanged. Run check_milestone_1 before and after any change that touches reading.
- **Baseline 2026-12-17, all 28 documents and Set A (scratch copy, no model calls):** 28 documents read; 6 multi-page PDFs; 13 questions load (10 answerable, 1 partial, 2 unanswerable); no cited page out of range; check_milestone_1 fails as expected (placeholders; no keys).
- Set A kinds: exact A01 A02 A07 A09; reworded A03 A06; table A04 A10; table across a page break A05; conflict A08; partial P01; unanswerable U01 U02. Groups hold 1 to 4 questions: a one-question gap is a tie.

## 4. Data and boundaries
- **Class pack (final):** 28 invented documents and `set_a.csv` (13 questions), persona **Wren Adalmar**. The owner copies exactly these into the repo (`set_a.csv` becomes `questions.csv`). Nothing else from outside the repo goes in. Where a note disagrees with the documents, the documents win.
- **Set A:** section 3 (the class set). **Set B:** job-posting questions, each requirement a question, scored against a key as supported, partial or missing; run on the finished assistant (E1); the repo gets the questions only. **Set C:** an interview question set; parked.
- **No tuning/held-out split in the class work.** All 13 Set A questions are the class evaluation set; the write-up says choices were made while looking at the same set. An independent check (new questions, Set B, a different persona) comes after the class parts.
- **Practice rows:** runs on the starter's sample documents are labelled `practice-` and never reported.
- The persona is a development set: the write-up says class results do not prove the approach generalises.

## 5. Contracts (docs/engine_contract.md, own words)
- **Verdict tag:** the answer ends with one line `[verdict: supported]`, `[verdict: partial]` or `[verdict: missing]`. `covered=false` exactly when `missing`.
- **Tag handling:** `code_checks` strips the tag before `phrase_match`; `tag_valid` passes or fails; no valid tag = **untagged**, counted separately (tag-miss rate), never supported. Hand scores are the truth.
- **Failure tags:** `search`, `answer` (in `went_wrong`), `validation_missed`, `key_wrong` (in `notes` as `tag=...`). `key_wrong`: fix the key, log it in docs/key_fixes.md, do not count it as a model failure.
- **Class files stay as the grader expects.** Extras live in sidecar files (tools/, docs/).

## 6. Validation levels
A claim passes only if every applicable level passes.
| Level | Test | Where | When |
|---|---|---|---|
| V0 Format | Reply parses; three fields; tag present and valid | `read_reply` | M3 |
| V1 Source real | Every cited source is a chunk that was given | `read_reply` | M3 |
| V3 Numbers and names | Every number, amount, date, percent and capitalised name in the answer appears in a cited chunk (normalise 1,200 and $410,000) | `code_checks` | M4 |
| V4 Right place | Cited document and page include the expected page or an `also=` page | `code_checks` | M4 |
| V5 Decline | `covered=false` exactly when unanswerable; a decline states no facts | `code_checks` | M4 |
| V6 Support (judge) | Supported and answers the question; a decline does not "answer" | `judge` | M4, advisory until agreement is measured |
| V7 Conflict | Where passages disagree, the answer names the right one or flags it (A08) | `code_checks` | M4 |
| V9 Trap strings | `must_not_say` text absent | `code_checks` | M4 |
| V8 Attribution (E3) | Claim tied to the right employer | `code_checks` | Extra |
| V2 Quote (E3, optional) | Quoted span appears in a retrieved chunk; sidecar script only | `tools/` | Extra |
**Metrics:** wrong-accept rate; false-decline rate; conflict-handled rate; tag-miss rate; recall and precision; judge agreement per criterion with disagreements; cost and seconds. Targets set after the baseline row.
**Accept-without-asking rule (proposal, parked until E4):** verbatim quote in one source, numbers and names present, no conflicting value elsewhere, one employer.

## 7. M2 search rows (same chunks, questions and top-k; run in this order)
Each row is one way of searching, tried on the same 13 questions. Keyword is cheapest (no model, no API), so it goes first as a reference.
| Row | Search | How | Cost |
|---|---|---|---|
| 1 | Keyword only (plain Python BM25) | sidecar `tools/keyword_row.py`, scored with the starter's `retrieval_scores`; if the harness can hold it, use it | free |
| 2 | Meaning only (embeddings) | `search_mode = "meaning"` | small |
| 3 | Hybrid: keyword list and meaning list merged by rank | `search_mode = "improved"` | small |
The class's required pair is **row 2 (before) and row 3 (after the one improvement)**. Row 1 is our extra reference and answers "do we even need embeddings?". Report recall and precision per row and per question, grouped exact, reworded, table (including across the break) and conflict. A one-question gap is a tie. "Hybrid did not help" is a valid result. Rows 2 and 3 go in `results.csv`; row 1 in `docs/search_rows.md` if it cannot.

## 8. Learning order and process (same shape as Project 1)
- One file at a time. Each ends with a **walkthrough** (plain words, "Code path" row: what calls what, which file to open) and you **explain it back**. Every engineer report carries the learning layer. After each explain-back the concept goes in `docs/LEARNING.md` (plain words, example, trade-off, how it fails, interview question, your own answer). Your "not clear" questions go in `docs/REVIEW_QUESTIONS.md`.
- Order of files (confirmed by the owner 2026-12-17): `assistant.py` and `helpers/shapes.py` (the loop, read only) then `parse.py`, `chunk.py`, `build_index.py`, `embed.py` and `store.py`, `retrieve.py`, `score_search.py`, `generate.py`, `score_answers.py`, `tools/`. Each is opened, run, explained, then changed.
- Spec, engineer rules, working log and handoff in the repo from day one; fake model for failure tests; record "before" first; after each experiment rank remaining failures and fix the largest; you hand-score before any AI score.
- PM and engineer chats run Sonnet at low effort; medium for steps 5 to 7 (search rows), step 12 (judge) and spec edits.

## 9. Build order (the engineer builds one step, then stops and reports)
Local `pre-*` tag before each step. The owner approves every commit and push.
| # | Step | Accept when | Explain this back |
|---|---|---|---|
| 0 | Repo from the template (in a Python venv, as in Project 1; the template's dev container stays in the repo unused); CLAUDE.md; docs/SPEC.md; working log, LEARNING, REVIEW_QUESTIONS, HANDOFF; model key and Pinecone key in .env through setup_check.py; `practice-` baseline on the sample set | setup_check passes; `.env` ignored; practice row logged | Why are keys in .env and not in code? |
| 1 | `tools/leak_check.py` (see docs/leak_check_requirements.md); test on a planted bad file | Passes on the repo; fails on the planted file. Rule 4 (28 documents, 13 rows) prints a visible `NOT ENFORCED YET` line until `tools/expected_documents.txt` and the question file exist | Why test the check itself? |
| G | **Owner copies docs/ and set_a.csv (two commands); engineer runs the loader and check_milestone_1 on the copy; owner reads the 13 questions against the documents and confirms each key (owner's cheat sheet)** | 28 documents and 13 questions load; one-line report; leak check runs with no `NOT ENFORCED YET` line | What does a failing check_milestone_1 tell us now? |
| 2 | M1a `clean_pages` | check_milestone_1 clean line passes | Why does a repeated footer hurt search? |
| 3 | M1b `chunk_pages` | chunk lines pass; no table split, including A05's | Why is chunk size a trade-off? One sentence. |
| 4 | M1c `read_page_with_model` for one table page | Markdown table rows; cost noted | When is reading a page as a picture worth the cost? |
| 5 | Row 1: keyword BM25 sidecar | Row 1 recorded with per-question and per-kind table | What can keyword search do that meaning cannot? |
| 6 | M2a `embed`, `store`, meaning search (row 2) | check_milestone_2 passes; row 2 | What is an embedding, in your words? |
| 7 | M2b hybrid (row 3) | Three rows compared; a one-question gap called a tie; one sentence on why it moved or not | Why merge by rank, not by score? |
| 8 | M3a prompt, JSON reply with tag, `read_reply` V0, V1, one retry | check_milestone_3 answer and retry lines pass | What does the retry add and cost? |
| 9 | M3b decline; **you hand-score ten answers before any AI score**; tags | check_milestone_3 passes | For each wrong one: search or answer? |
| 10 | M4a `code_checks` V3, V4, V5, `tag_valid`; planted-trap tests with a fake reply | check_milestone_4 code lines pass; traps fail as designed | Why does V3 look at cited chunks only? |
| 11 | M4b V7, V9; `tools/validation_summary.py` reads the runs file | Summary matches a hand count | What does wrong-accept mean in a product? |
| 12 | M4c `judge` V6; `tools/agreement.py`; judge advisory | Agreement recorded with disagreements | Where did the judge disagree with you, and who was right? |
| 13 | M4d two versions compared; one paragraph | check_milestone_4 passes; both in results.csv | Which is better, by which numbers? |
| E1 | **Set B, run on the finished assistant before the write-up:** job-posting questions scored supported, partial or missing against the key | Rows labelled Set B; each wrong answer tagged; wrong-accept (said supported or partial where the key says missing) reported | Which requirements does the evidence not meet, and does the assistant say so instead of inventing? |
| E5 | **Second Set B run (after E1):** the same questions against a separate, labelled index that adds extra fictional documents to the 28; reported apart from the first run | Rows labelled with the second index name; each row compared with its expected verdict | Which verdicts changed when evidence was added, and did the assistant still decline the ones that stayed missing? |
| 14 | Submit: README with AI-help line; WRITEUP.md, one page (documents and audience, scores, better version and why, where it still fails, what next, Set B result if run, development-set caveat); leak check; owner pushes; link posted in #project-showcase | Brief's list met (map in section 2); due 2027-01-03 | What would you test next? |
| E4 | **Autonomy gate (agentic step), after the class parts:** for each answer the system decides accept or hand to a person, using the validation levels; every decision logged; compared with your hand scores | Wrong-accept rate among auto-accepted answers and share auto-accepted reported; planted traps always go to a person; README gains an AI-use section: autonomy level per layer (low in the product, gated in the build, advisory in evaluation) | Which decisions may the system make alone, and how do we know? |
| E3 | V8 and optional quote-span script | A planted other-employer claim fails V8 | Why does attribution matter for career evidence? |
| E2 | Word conversion outside helpers/; same questions, same answers on a docx and its PDF | check_milestone_1 before and after | Why convert outside the starter's reader? |
**Cut order (what we drop first if time runs short): E2, then E3, then E4, then E5. Keep E1. Checkpoint Monday 2026-12-28 (proposed): if step 13 is not done, skip the extras and go to step 14. Due 2027-01-03.**
