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
