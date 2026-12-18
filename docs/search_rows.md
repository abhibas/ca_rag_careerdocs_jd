# Search rows

One section per search row. Rows 2 and 3 go in `results.csv` through `run_eval.py`; Row 1 lives here because the harness holds only the search modes `meaning` and `improved` (SPEC section 7, D32).

## Row 1: keyword search (BM25), 2026-12-18
Reproduce every number with `python tools/keyword_row.py` (no model, embedding or Pinecone calls). Same chunks, same 13 questions and same top-4 as the later rows. The two table pages come from the frozen model reads in `page_cache/`.

Settings: chunk_size 500, top_k 4, 78 chunks, BM25 k1 1.5, b 0.75

Scored with `retrieval_scores` (pipeline/score_search.py): recall = expected places found / expected places; precision = relevant chunks / chunks returned. Unanswerable questions (U01, U02) have no expected place and are `n/a`. The "also" pages in the notes column are not counted; only the `sources` column is. "Duplicate slots" counts how many of the 4 returned chunks have text identical to another returned chunk (D26).

| id | kind | expected | found (top 4) | recall | precision | duplicate slots |
|---|---|---|---|---|---|---|
| A01 | exact | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#1, pricing_test_report.pdf#3, pricing_test_report.pdf#1 | 1.00 | 0.50 | 0 |
| A02 | exact | one_on_one_notes.md#1 | one_on_one_notes.md#1, short_answers.txt#1, self_review_2023.md#1, billing_rewrite_story.md#1 | 1.00 | 0.25 | 0 |
| A03 | reworded | experiment_results.pdf#1 | experiment_results.pdf#2, onboarding_prd.pdf#2-3, onboarding_story.md#1, onboarding_prd.pdf#1 | 0.00 | 0.00 | 0 |
| A04 | table | experiment_results.pdf#1 | experiment_results.pdf#1, bootcamp_note.txt#1, pricing_test_report.pdf#1, onboarding_prd.pdf#1 | 1.00 | 0.25 | 0 |
| A05 | table_across_break | pricing_test_report.pdf#2 | pricing_test_report.pdf#2-3, pricing_test_report.pdf#3, qa_two_jobs.txt#1, pricing_test_report.pdf#3 | 1.00 | 0.25 | 0 |
| A06 | reworded | pricing_test_report.pdf#1 | pricing_test_report.pdf#3, voice_memo.txt#1, pricing_test_report.pdf#1, cover_letter_fallowdene.md#1 | 1.00 | 0.25 | 0 |
| A07 | exact | annual_review_2023.pdf#1 | qa_two_jobs.txt#1, billing_rewrite_story.md#1, bootcamp_note.txt#1, pricing_test_report.pdf#3 | 0.00 | 0.00 | 0 |
| A08 | conflict | experiment_results.pdf#1 | conflicting_numbers.txt#1, profile_about.txt#1, two_jobs_similar_projects.md#1, self_review_2023.md#1 | 0.00 | 0.00 | 0 |
| A09 | exact | onboarding_prd.pdf#1 | two_jobs_similar_projects.md#1, peer_feedback_2023.md#1, onboarding_story.md#1, profile_about.txt#1 | 0.00 | 0.00 | 0 |
| A10 | table | treasurer_report.pdf#1 | volunteer_and_education_notes.md#1, treasurer_report.pdf#1, pricing_test_report.pdf#3, onboarding_prd.pdf#1 | 1.00 | 0.25 | 0 |
| U01 | unanswerable | none | cover_letter_fallowdene.md#1, onboarding_prd.pdf#1, pricing_test_report.pdf#1, peer_feedback_2023.md#1 | n/a | n/a | 0 |
| U02 | unanswerable | none | annual_review_2023.pdf#1, pricing_test_report.pdf#3, peer_feedback_2023.md#1, volunteer_and_education_notes.md#1 | n/a | n/a | 0 |
| P01 | partial | onboarding_prd.pdf#1 | two_jobs_similar_projects.md#1, billing_status_emails.txt#1, billing_rewrite_story.md#1, qa_two_jobs.txt#1 | 0.00 | 0.00 | 0 |

| kind | questions | average recall | average precision |
|---|---|---|---|
| exact | 4 | 0.50 | 0.19 |
| reworded | 2 | 0.50 | 0.12 |
| table | 2 | 1.00 | 0.25 |
| table_across_break | 1 | 1.00 | 0.25 |
| conflict | 1 | 0.00 | 0.00 |
| partial | 1 | 0.00 | 0.00 |
| all scored questions | 11 | 0.55 | 0.16 |

Duplicate share: 0 of 52 returned slots hold text identical to another slot in the same top 4 (0%).
Model calls made by this script: 0

### What this row shows
- Keyword search found the expected place for 6 of the 11 scored questions (recall 0.55 on average) and filled most of the 4 slots with other chunks (precision 0.16). With one expected place per question, precision cannot go above 0.25 unless a second returned chunk covers the same place, so low precision is expected here; recall is the number to read first.
- By kind: table questions (3 of 3, counting the one across the page break) were found; the two reworded questions split (A06 found, A03 missed); two of the four exact questions (A07, A09), the conflict question (A08) and the partial question (P01) were missed. I have not yet looked at why any of the misses happened.
- Groups hold 1 to 4 questions, so a one-question gap between groups or rows is a tie.
- The duplicate share is 0 of 52 slots: no question had two identical chunks in its top 4 on this row. The repeated body paragraphs did not show up as repeats here, but the other rows may differ.
- No claim is made about meaning search; rows 2 and 3 come next (steps 6 and 7).

### Worked examples and a comparison with the starter's search (2026-12-18)
Reproduce with `python tools/search_walkthrough.py` (no model, embedding or Pinecone calls; add question ids to see others). It runs BM25 and the starter's "shared words" search (how many of the question's space-separated words a chunk contains) on the same chunks. The starter's search normally reads its chunks from Pinecone; here the same chunks are read locally.

| id | kind | BM25 recall / precision | shared words recall / precision |
|---|---|---|---|
| A01 | exact | 1.00 / 0.50 | 1.00 / 0.25 |
| A02 | exact | 1.00 / 0.25 | 1.00 / 0.25 |
| A03 | reworded | 0.00 / 0.00 | 0.00 / 0.00 |
| A04 | table | 1.00 / 0.25 | 0.00 / 0.00 |
| A05 | table_across_break | 1.00 / 0.25 | 1.00 / 0.50 |
| A06 | reworded | 1.00 / 0.25 | 0.00 / 0.00 |
| A07 | exact | 0.00 / 0.00 | 0.00 / 0.00 |
| A08 | conflict | 0.00 / 0.00 | 1.00 / 0.25 |
| A09 | exact | 0.00 / 0.00 | 0.00 / 0.00 |
| A10 | table | 1.00 / 0.25 | 1.00 / 0.25 |
| P01 | partial | 0.00 / 0.00 | 1.00 / 0.25 |
BM25: average recall 0.55, average precision 0.16 over 11 scored questions
shared words: average recall 0.55, average precision 0.16 over 11 scored questions

- **A tie overall, with different winners.** Both searches found the expected page for 6 of the 11 questions (recall 0.55, precision 0.16). BM25 found A04 and A06 that shared words missed; shared words found A08 and P01 that BM25 missed. A one-question gap is a tie, and here the gap is zero.
- **Worked example, A01 (found).** Question: "What was the code name of the pricing plan that was adopted?" Expected place `pricing_test_report.pdf#1`. BM25 returned 4 chunks; 2 are on that page, so recall = 1 of 1 = 1.00 and precision = 2 of 4 = 0.50. Shared words returned 4 chunks; 1 is on that page, so recall 1.00 and precision 0.25. The answer ("Heron") is in the chunk `pricing_test_report-p1-c0`; only BM25 returned that chunk. Shared words got its credit from another chunk on the same page that does not contain "Heron".
- **Scoring limit this shows.** `retrieval_scores` counts a chunk as relevant when it is on the expected page, not when it holds the answer. So a page-level hit can look like success when the answer chunk was not retrieved. Read recall as "found the right page".
- **Worked example, A07 (missed, labelled exact).** Question: "How many pricing tests were run in all?" Expected place `annual_review_2023.pdf#1`; the answer ("12 tests") sits in a table row of the chunk `annual_review_2023-p1-c4`, which contains only two of the question's words ("pricing", "tests"). The question's other words ("how", "many", "were", "run", "in", "all") are not in it. Both searches returned 4 chunks elsewhere: recall = 0 of 1 = 0.00, precision = 0 of 4 = 0.00. The label "exact" describes the answer (one plain fact), not the wording of the question.
- **Also missed, A09:** the answer ("Ilse Kovac") is in `onboarding_prd.pdf#1`, which shares only "designer", "engineers", "the", "was" with the question; chunks that talk about the onboarding project more were ranked above it. A03: the question's words ("lower", "share", "gave up") are not the document's ("cut drop-off by 7 points").


## Row 2: search by meaning (embeddings), 2026-12-18
Recorded by `python run_eval.py --label "row2-meaning"` (one run, `runs/20261218-142017-row2-meaning.csv`, the `row2-meaning` row in `results.csv`). Index built once by `build_index.py`: 78 chunks, qwen/qwen3-embedding-8b, 4096 numbers per chunk, 28 seconds. Settings: chunk_size 500, top_k 4, `search_mode = "meaning"`. Per-question numbers below are the saved run's, so they match `results.csv`.

| id | kind | expected | found (top 4) | recall | precision |
|---|---|---|---|---|---|
| A01 | exact | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#3, pricing_test_report.pdf#3, pricing_test_report.pdf#1 | 1.00 | 0.25 |
| A02 | exact | one_on_one_notes.md#1 | kestrel9_checklist.md#1, onboarding_prd.pdf#1, onboarding_prd.pdf#1-2, onboarding_prd.pdf#2 | 0.00 | 0.00 |
| A03 | reworded | experiment_results.pdf#1 | experiment_results.pdf#1, onboarding_story.md#1, onboarding_prd.pdf#1, conflicting_numbers.txt#1 | 1.00 | 0.25 |
| A04 | table | experiment_results.pdf#1 | experiment_results.pdf#1, two_jobs_similar_projects.md#1, onboarding_prd.pdf#1, conflicting_numbers.txt#1 | 1.00 | 0.25 |
| A05 | table_across_break | pricing_test_report.pdf#2 | pricing_test_report.pdf#3, #1, #1, #2-3 | 1.00 | 0.25 |
| A06 | reworded | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#3, reporting_tool_impact_summary.pdf#1, pricing_test_report.pdf#1 | 1.00 | 0.25 |
| A07 | exact | annual_review_2023.pdf#1 | pricing_test_report.pdf#1, #3, #1, #3 | 0.00 | 0.00 |
| A08 | conflict | experiment_results.pdf#1 | experiment_results.pdf#1, conflicting_numbers.txt#1, onboarding_story.md#1, onboarding_prd.pdf#1 | 1.00 | 0.25 |
| A09 | exact | onboarding_prd.pdf#1 | profile_about.txt#1, two_jobs_similar_projects.md#1, self_review_2023.md#1, conflicting_numbers.txt#1 | 0.00 | 0.00 |
| A10 | table | treasurer_report.pdf#1 | treasurer_report.pdf#1, volunteer_and_education_notes.md#1, pricing_test_report.pdf#3, voice_memo.txt#1 | 1.00 | 0.25 |
| U01, U02 | unanswerable | none | (not scored) | n/a | n/a |
| P01 | partial | onboarding_prd.pdf#1 | billing_status_emails.txt#1, billing_rewrite_story.md#1, billing_status_emails.txt#1, peer_feedback_2023.md#1 | 0.00 | 0.00 |

| kind | questions | average recall | average precision |
|---|---|---|---|
| exact | 4 | 0.25 | 0.06 |
| reworded | 2 | 1.00 | 0.25 |
| table | 2 | 1.00 | 0.25 |
| table_across_break | 1 | 1.00 | 0.25 |
| conflict | 1 | 1.00 | 0.25 |
| partial | 1 | 0.00 | 0.00 |
| all scored questions | 11 | 0.64 | 0.16 |

Duplicate share (D26): 0 of 52 slots in a re-run of the same search by `tools/keyword_row_pinecone.py --meaning` (identical text in the same top 4).

**Run-to-run wobble (a finding).** Meaning search was not perfectly steady. Three runs of the same 13 questions found the right page for 7, 7 and 6 of 11 questions; only A06 moved (its page-1 chunk fell out of the top 4 once). `runs/model_calls.csv` shows the embedding calls were answered by different providers (PrimeIntellect, DeepInfra, Nebius) of the same model name, and the tiny differences in their vectors are the likely cause. Not verified. `results.csv` keeps the first run (recall 0.64).

## Row 1b: Pinecone keyword search alone (D34), 2026-12-18
Reproduce with `python tools/keyword_row_pinecone.py` (0 model calls). Same 78 chunks, 13 questions, top 4. This is the harness `search_by_keyword` that hybrid will use; Row 1 is the local BM25 in `tools/keyword_row.py`.

| id | kind | expected | found (top 4) | recall | precision | duplicate slots |
|---|---|---|---|---|---|---|
| A01 | exact | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#1, #3, #1 | 1.00 | 0.50 | 0 |
| A02 | exact | one_on_one_notes.md#1 | one_on_one_notes.md#1, short_answers.txt#1, self_review_2023.md#1, billing_rewrite_story.md#1 | 1.00 | 0.25 | 0 |
| A03 | reworded | experiment_results.pdf#1 | experiment_results.pdf#2, onboarding_prd.pdf#2-3, onboarding_story.md#1, onboarding_prd.pdf#1 | 0.00 | 0.00 | 0 |
| A04 | table | experiment_results.pdf#1 | onboarding_prd.pdf#1, #2, #2, experiment_results.pdf#1 | 1.00 | 0.25 | 3 |
| A05 | table_across_break | pricing_test_report.pdf#2 | pricing_test_report.pdf#2-3, #3, #3, billing_rewrite_story.md#1 | 1.00 | 0.25 | 0 |
| A06 | reworded | pricing_test_report.pdf#1 | pricing_test_report.pdf#3, voice_memo.txt#1, pricing_test_report.pdf#1, cover_letter_fallowdene.md#1 | 1.00 | 0.25 | 0 |
| A07 | exact | annual_review_2023.pdf#1 | qa_two_jobs.txt#1, billing_rewrite_story.md#1, bootcamp_note.txt#1, pricing_test_report.pdf#3 | 0.00 | 0.00 | 0 |
| A08 | conflict | experiment_results.pdf#1 | conflicting_numbers.txt#1, profile_about.txt#1, two_jobs_similar_projects.md#1, self_review_2023.md#1 | 0.00 | 0.00 | 0 |
| A09 | exact | onboarding_prd.pdf#1 | two_jobs_similar_projects.md#1, peer_feedback_2023.md#1, onboarding_story.md#1, profile_about.txt#1 | 0.00 | 0.00 | 0 |
| A10 | table | treasurer_report.pdf#1 | volunteer_and_education_notes.md#1, treasurer_report.pdf#1, pricing_test_report.pdf#3, reporting_tool_retro.md#1 | 1.00 | 0.25 | 0 |
| U01, U02 | unanswerable | none | (not scored) | n/a | n/a | 0 |
| P01 | partial | onboarding_prd.pdf#1 | two_jobs_similar_projects.md#1, billing_status_emails.txt#1, billing_rewrite_story.md#1, qa_two_jobs.txt#1 | 0.00 | 0.00 | 0 |

| kind | questions | average recall | average precision |
|---|---|---|---|
| exact | 4 | 0.50 | 0.19 |
| reworded | 2 | 0.50 | 0.12 |
| table | 2 | 1.00 | 0.25 |
| table_across_break | 1 | 1.00 | 0.25 |
| conflict | 1 | 0.00 | 0.00 |
| partial | 1 | 0.00 | 0.00 |
| all scored questions | 11 | 0.55 | 0.16 |

Duplicate share: 3 of 52 slots (6%), all in A04 (one chunk text repeated across slots; Row 1's BM25 had 0).

## Comparison: Row 1, Row 1b, Row 2 (2026-12-18)
**Page** = recall by page (1 = the expected page was in the top 4; this is the class recall). **Answer** = ADVISORY answer-in-chunk (D33): the expected_phrase is inside any top-4 chunk (`tools/phrase_in_chunk.py`, which re-ran Row 2 with 13 new embeddings; it never replaces recall in results.csv).

| id | kind | R1 page | R1 answer | R1b page | R1b answer | R2 page | R2 answer |
|---|---|---|---|---|---|---|---|
| A01 | exact | 1 | yes | 1 | yes | 1 | yes |
| A02 | exact | 1 | yes | 1 | yes | 0 | yes |
| A03 | reworded | 0 | no | 0 | no | 1 | yes |
| A04 | table | 1 | yes | 1 | yes | 1 | yes |
| A05 | table_across_break | 1 | yes | 1 | yes | 1 | yes |
| A06 | reworded | 1 | yes | 1 | yes | 1 | yes |
| A07 | exact | 0 | no | 0 | no | 0 | no |
| A08 | conflict | 0 | yes | 0 | yes | 1 | yes |
| A09 | exact | 0 | yes | 0 | yes | 0 | no |
| A10 | table | 1 | yes | 1 | yes | 1 | yes |
| P01 | partial | 0 | no | 0 | no | 0 | no |
| **total of 11** | | **6** | **8** | **6** | **8** | **7** | **8** |

- **Row 2 (0.64) against Rows 1 and 1b (0.55): 7 against 6 of 11 questions, a one-question gap. That is a tie.** The answer-in-chunk count is 8 of 11 for all three. Row 1 and Row 1b are the same on page and answer for every question except Row 1b's duplicate slots in A04.
- **Different winners.** Meaning search found A03 (reworded) and A08 (conflict), which keyword search missed; keyword search found A02, which meaning search missed. A06 (reworded) was found by all three.
- **Row 2 misses, one line each:** A02: the answer phrase IS in a retrieved chunk (`kestrel9_checklist.md`), so page credit was wrong (the expected page is `one_on_one_notes.md`; the answer sits in a different file too). A07: the phrase is in no top-4 chunk, a real miss. A09: not in any top-4 chunk, a real miss (keyword search had it in a chunk but on another page). P01: the phrase is in no top-4 chunk, a real miss.
- **Keyword rows got "answer yes, page no" for A08 and A09:** the phrase appears in a retrieved chunk that is not on the expected page, so page credit was wrong the other way.
- Duplicate slots in the top 4: Row 1 0 of 52, Row 1b 3 of 52 (6%), Row 2 0 of 52 (0%).
- No claim about hybrid.

### Row 2 worked examples (2026-12-18)
Row 2 is the first run; three runs of the same questions gave 7, 7 and 6 of 11 right pages, so a one-question gap is a tie.
- **A03 (reworded), meaning found it, keyword missed.** "How much lower was the share of new users who gave up during setup after the redesign?" Expected `experiment_results.pdf#1` (table: control 38% drop-off, redesign 31%; phrase "7 points"). Keyword search missed: the question says "gave up" and "lower share", the page says "drop-off". Meaning search ranked `experiment_results.pdf#1` first (recall 1.00): the words differ, the meaning is close.
- **A02 (exact), meaning scored 0, but the answer was retrieved.** "What is the launch checklist called, and how many teams use it?" Expected `one_on_one_notes.md#1` (a passing mention). Meaning search returned `kestrel9_checklist.md#1` first, the checklist's own document ("Kestrel-9 launch checklist ... Adopted by 6 product teams"). Page recall 0.00, but the phrase "Kestrel-9" is in a top-4 chunk (advisory count: yes). Keyword search matched the notes file and got the page credit. Page credit was wrong here, not the search. Five documents contain the phrase.
- **A07 (exact), a real miss for all three rows.** "How many pricing tests were run in all?" Expected `annual_review_2023.pdf#1` (the "12 tests" table row). Meaning search returned four `pricing_test_report.pdf` chunks (same topic); the phrase is in none of them. Topic neighbours can crowd out a short table row that holds the number.

## Row 3: hybrid search (meaning + Pinecone keyword, merged by rank), 2026-12-18
Same 78 chunks, 13 questions, top 4. 10 candidates from each list, reciprocal rank fusion (score 1 / (60 + rank), added per chunk id), no de-duplication of identical text (D40). Run `row3-hybrid` in `results.csv`: recall 0.73, precision 0.18, phrase_match 0.73.

| id | kind | expected | found (top 4) | recall | precision |
|---|---|---|---|---|---|
| A01 | exact | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#3, #1, #3 | 1.00 | 0.25 |
| A02 | exact | one_on_one_notes.md#1 | kestrel9_checklist.md#1, one_on_one_notes.md#1, onboarding_prd.pdf#1, short_answers.txt#1 | 1.00 | 0.25 |
| A03 | reworded | experiment_results.pdf#1 | onboarding_story.md#1, experiment_results.pdf#1, onboarding_prd.pdf#1, experiment_results.pdf#2 | 1.00 | 0.25 |
| A04 | table | experiment_results.pdf#1 | experiment_results.pdf#1, pricing_test_report.pdf#2, onboarding_prd.pdf#1, two_jobs_similar_projects.md#1 | 1.00 | 0.25 |
| A05 | table_across_break | pricing_test_report.pdf#2 | pricing_test_report.pdf#3, #2-3, #1, #1 | 1.00 | 0.25 |
| A06 | reworded | pricing_test_report.pdf#1 | voice_memo.txt#1, pricing_test_report.pdf#3, #1, reporting_tool_impact_summary.pdf#1 | 1.00 | 0.25 |
| A07 | exact | annual_review_2023.pdf#1 | pricing_test_report.pdf#3, #1, #1, qa_two_jobs.txt#1 | 0.00 | 0.00 |
| A08 | conflict | experiment_results.pdf#1 | conflicting_numbers.txt#1, experiment_results.pdf#1, profile_about.txt#1, two_jobs_similar_projects.md#1 | 1.00 | 0.25 |
| A09 | exact | onboarding_prd.pdf#1 | two_jobs_similar_projects.md#1, profile_about.txt#1, peer_feedback_2023.md#1, self_review_2023.md#1 | 0.00 | 0.00 |
| A10 | table | treasurer_report.pdf#1 | treasurer_report.pdf#1, volunteer_and_education_notes.md#1, pricing_test_report.pdf#3, voice_memo.txt#1 | 1.00 | 0.25 |
| U01, U02 | unanswerable | none | (not scored) | n/a | n/a |
| P01 | partial | onboarding_prd.pdf#1 | billing_status_emails.txt#1, billing_rewrite_story.md#1, peer_feedback_2023.md#1, billing_status_emails.txt#1 | 0.00 | 0.00 |

| kind | questions | average recall | average precision |
|---|---|---|---|
| exact | 4 | 0.50 | 0.13 |
| reworded | 2 | 1.00 | 0.25 |
| table | 2 | 1.00 | 0.25 |
| table_across_break | 1 | 1.00 | 0.25 |
| conflict | 1 | 1.00 | 0.25 |
| partial | 1 | 0.00 | 0.00 |
| all scored questions | 11 | 0.73 | 0.18 |

Duplicate slots (same chunk twice in a top 4): 0 (a chunk found by both lists takes one slot). Page repeats of the same page (for example pricing_test_report.pdf#3 twice) are different chunks and stay.

### Four-row comparison (2026-12-18)
Page = right page found (1 or 0); answer = expected phrase in a top-4 chunk (advisory, D33). Rows 1, 1b, 2 as in the table above; Row 3 from `tools/phrase_in_chunk.py --row3`.

| id | kind | R1 page | R1 answer | R1b page | R1b answer | R2 page | R2 answer | R3 page | R3 answer |
|---|---|---|---|---|---|---|---|---|---|
| A01 | exact | 1 | yes | 1 | yes | 1 | yes | 1 | yes |
| A02 | exact | 1 | yes | 1 | yes | 0 | yes | 1 | yes |
| A03 | reworded | 0 | no | 0 | no | 1 | yes | 1 | yes |
| A04 | table | 1 | yes | 1 | yes | 1 | yes | 1 | yes |
| A05 | table_across_break | 1 | yes | 1 | yes | 1 | yes | 1 | yes |
| A06 | reworded | 1 | yes | 1 | yes | 1 | yes | 1 | yes |
| A07 | exact | 0 | no | 0 | no | 0 | no | 0 | no |
| A08 | conflict | 0 | yes | 0 | yes | 1 | yes | 1 | yes |
| A09 | exact | 0 | yes | 0 | yes | 0 | no | 0 | yes |
| A10 | table | 1 | yes | 1 | yes | 1 | yes | 1 | yes |
| P01 | partial | 0 | no | 0 | no | 0 | no | 0 | no |
| **total of 11** | | **6** | **8** | **6** | **8** | **7** | **8** | **8** | **9** |

- **Row 3 (0.73) against Row 2 (0.64): 8 against 7 of 11, one question. That is a tie**, and Row 2's own runs gave 7, 7 and 6. Against Rows 1 and 1b (6 of 11) the gap is two questions: small, still within noise for 11 questions; not a proven win.
- **Gained against Row 2:** A02 (the keyword list brought `one_on_one_notes.md#1` in at rank 2 beside the checklist document). **Lost:** none. A03 and A08 stayed found (meaning list carried them). A09 now has the phrase in a chunk (answer yes) but not on the expected page.
- **Why it moved:** the two lists miss different questions (keyword got A02, meaning got A03 and A08), and rank fusion keeps what both rank well plus one from each side.
- **A07 and P01 are real misses for every row** (the phrase is in no top-4 chunk). A09's page credit stays 0 in every row.
- **Does hybrid earn its cost?** Cost: one extra Pinecone keyword query per question (no model call; the embedding is already paid for) and about 15 lines of code. Gain: one question, inside the noise. On this evidence: not proven. It does no harm and fixes the A02 kind of miss, but I cannot call it better than meaning search.
