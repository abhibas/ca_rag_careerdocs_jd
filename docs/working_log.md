# Working log

Dated, newest first. One entry per step.

### 2026-12-17: step 0, repo basics and practice baseline
- **What changed:** `.gitignore` gained `tools/leak_terms.local` and `.venv/`. Removed two unused sample PDFs (council-minutes, impact-report) and `project_2_instructions.md`. Kept `sample_documents/parking-permit-regulations.pdf` (hard-coded in check_milestone_1) and `sample_questions.csv` (settings.toml points at it until step G). Tag `pre-0` made before edits.
- **What was run and the result:** venv (Python 3.13.7) with `pip install -r requirements.txt`; `pip check` clean. Owner ran `setup_check.py` and typed the keys; `.env` is ignored and absent from `git status`. `build_index.py`: 3 documents, 13 pages, 56 chunks, embedded with qwen/qwen3-embedding-8b, stored in Pinecone index document-assistant (72 s). `run_eval.py --label "practice-baseline"`: 18 questions, phrase_match 0.33, declined_correctly 0.00, 18 chat requests, 11153 tokens, 33 s. Row added to results.csv (practice, never reported). Run file is in runs/.
- **What was not verified:** the model and provider in `.env` (not read, by rule); prices in settings.toml were 0 at run time, so that row shows $0.0000 (set afterwards: commit e6b0db7). Default-model prices on OpenRouter 2026-12-17 (per 1M tokens): gemma-4-26b-a4b-it $0.0765 in, $0.2295 out; qwen3-embedding-8b $0.01. The practice run is roughly $0.003.
- **Changes against the spec (for the PM):** (1) Environment is a venv, as in Project 1, not the dev container. SPEC step 0 says "dev container, as in Project 1", but Project 1 used a venv; CLAUDE.md rule on the dev container should change to match. Docker and VS Code are a later learning step. (2) Template cleanup done early, with owner permission.
- **Proposed next step:** commit step 0 after owner yes; then step 1 (`tools/leak_check.py`).

### 2026-12-18: step 2, clean the pages (`clean_pages`)
- **What changed:** `pipeline/parse.py`: `clean_pages` built (plain Python). Removes (1) page-number lines ("Page 3", "Page 3 of 6", "3 of 6"; a bare number only as the first or last line of a page), (2) runs of 5+ one-letter lines, (3) header/footer lines: in the first or last two lines of a page, same (digits blurred) on at least 75% of a document's pages and at least 3 pages, 60 characters or fewer, not ending like a sentence. Pages keep order, source and page number; only `text` changes. `read_page_with_model` untouched. Tag `pre-2` before edits.
- **What was run and the result:** `check_milestone_1` before: 1 of 5 pass. After: 2 of 5 pass (`clean_pages` now passes; the documents line was already passing). `chunk_pages`, `read_page_with_model` and `pages_to_read_with_model` still fail, as expected. On the check's made-up report: header, page numbers and 14 one-letter lines removed, "Decision: approved" kept on both pages. On the 28 real documents (38 pages): 0 lines removed. The real documents have no headers, footers, page numbers or one-letter runs. Their repeated lines are body paragraphs (about 20 distinct lines repeat on 2 or 3 pages in 5 PDFs), and the rule leaves them alone. Survival check: 11 expected phrases on their cited pages, all still found after cleaning (also all found before). No model calls.
- **What was not verified:** cleaning on other kinds of documents (scanned pages, running titles with changing text); the three chunking and model checks (steps 3 and 4).
- **Changes against the spec (for the PM):** none to the spec. Finding: on these 28 documents `clean_pages` is a no-op in practice; the made-up test pages are the only place it removes anything. Repeated body paragraphs across and within documents are kept on purpose; they may show up as near-duplicate chunks in search (to watch at steps 5 to 7).
- **Proposed next step:** commit after owner yes; owner answers the explain-back; then the PM's step 3 work order (chunking).

### 2026-12-17: step G, persona documents and questions in
- **What changed:** `tools/leak_check.py`: allowed name `documents/short_answers.txt` added (rule 3); rule 4 now ignores `documents/.gitkeep` (the template's empty-folder placeholder, which otherwise shows as 1 extra document). `settings.toml` now points at `documents` and `questions.csv`. `sample_questions.csv` removed with `git rm`. The PM's 28 documents, `questions.csv` and `tools/expected_documents.txt` are committed as given, unedited. Tag `pre-G` before edits.
- **What was run and the result:** leak check: exit 0, no `NOT ENFORCED YET` line, no long-token hit. Loader (no model calls): 28 documents (8 PDFs, 6 of them multi-page; 38 pages), 13 questions (10 answerable, 1 partial, 2 unanswerable), no cited page out of range. `check_milestone_1`: 1 of 5 pass. Passing: the documents-load line (38 pages, 81 chunks at 500 characters). Failing: `clean_pages`, `chunk_pages`, `read_page_with_model` (all unbuilt, as expected), plus the line that `pages_to_read_with_model` in `settings.toml` is empty. No model calls were made (`runs/model_calls.csv` does not exist).
- **What was not verified:** the 13 keys (the owner confirms by hand); whether the real terms catch what they should (file not read); `check_milestone_1` also needs a model for its fourth check once `read_page_with_model` exists.
- **Changes against the spec (for the PM):** (1) Rule 4 ignores `documents/.gitkeep`. (2) The work order expected only the three unbuilt-function failures. A fourth line fails: `pages_to_read_with_model` is empty in `settings.toml`. That setting belongs with step 4 (choose one table page, for example one of the table pages in `experiment_results.pdf` or `pricing_test_report.pdf`); I did not change it. (3) The work order says 6 multi-page PDFs: confirmed; there are 8 PDFs in all.
- **Proposed next step:** owner confirms the keys; commit after yes; then the PM's step 2 work order.

### 2026-12-17: step 1, leak check
- **What changed:** new `tools/leak_check.py` (tag `pre-1` before). Scans tracked, staged and new-not-ignored files (includes `runs/` and `runs/model_calls.csv`). Rule 1 key-shaped strings, `KEY=value`, `.env` in repo; rule 2 private terms from `tools/leak_terms.local` in file names and text, PDFs read with pypdf, missing or empty terms file fails; rule 3 forbidden file-name words; rule 4 six question columns now, 28 documents and 13 rows once `tools/expected_documents.txt` exists, else prints `RULE 4 NOT ENFORCED YET` and exits 0; rule 5 prints rule, file and line only.
- **What was run and the result:** on the repo: exit 0, `RULE 4 NOT ENFORCED YET` line, clean. Planted test in a temp git repo with a dummy terms file: planted file with the term, a fake key, an `.env`, an `answers_final.txt`, a PDF holding the term, a `runs/` file with the term and a bad question header failed with rules 1, 2, 3 and 4, exit 1, and neither the term nor the fake key appeared in the output. Missing terms file: exit 1. Empty terms file: exit 1. Rule 4 enforced on a fixture: missing document and wrong row count both failed. Temp files removed.
- **What was not verified:** whether your real terms catch what you care about (file not read, by rule); rule 4 on the real 28 documents (step G); false positives on the future 28 PDFs and `runs/` files.
- **Changes against the spec (for the PM):** (1) Also scans new files that are not yet tracked or staged, so a leak is caught before `git add`. (2) Rule 3 matches whole words in a name (split on non-letters). Two project names are allowed by a list in the script: `pipeline/score_answers.py` and `docs/key_fixes.md`. `word` is also a forbidden name word, and `.doc`/`.docx` files fail. (3) Rule 1 long-token pattern is 40+ characters mixing letters and digits; it may flag long hashes.
- **Proposed next step:** commit after owner yes; then wait for the PM (step G or step 2 work order).

### 2026-12-17: helper change, per-call model log
- **What changed:** `helpers/models.py` gained `_log_call`, called from `_send` and `embed`. It appends one line per call to `runs/model_calls.csv`. Why: `:floor` can switch providers, and `results.csv` only stores the name from `.env`.
- **What was run and the result:** one chat call and one embedding call as a test; the log showed the real model and provider (Chutes for chat, DeepInfra for embedding). Test file removed afterwards.
- **What was not verified:** a full `run_eval.py` run with the change; `check_milestone_*` not run.
- **Changes against the spec (for the PM):** lifts the helpers/ rule for this one file, on the owner's approval. See docs/PM_HANDOFF.md.
- **Proposed next step:** wait for the PM's work orders.

## Entry template
### YYYY-MM-DD: step N, title
- **What changed:**
- **What was run and the result:**
- **What was not verified:**
- **Changes against the spec (for the PM):**
- **Proposed next step:**
