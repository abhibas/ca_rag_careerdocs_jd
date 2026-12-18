# Working log

Dated, newest first. One entry per step.

### 2026-12-17: step 0, repo basics and practice baseline
- **What changed:** `.gitignore` gained `tools/leak_terms.local` and `.venv/`. Removed two unused sample PDFs (council-minutes, impact-report) and `project_2_instructions.md`. Kept `sample_documents/parking-permit-regulations.pdf` (hard-coded in check_milestone_1) and `sample_questions.csv` (settings.toml points at it until step G). Tag `pre-0` made before edits.
- **What was run and the result:** venv (Python 3.13.7) with `pip install -r requirements.txt`; `pip check` clean. Owner ran `setup_check.py` and typed the keys; `.env` is ignored and absent from `git status`. `build_index.py`: 3 documents, 13 pages, 56 chunks, embedded with qwen/qwen3-embedding-8b, stored in Pinecone index document-assistant (72 s). `run_eval.py --label "practice-baseline"`: 18 questions, phrase_match 0.33, declined_correctly 0.00, 18 chat requests, 11153 tokens, 33 s. Row added to results.csv (practice, never reported). Run file is in runs/.
- **What was not verified:** the model and provider in `.env` (not read, by rule); prices in settings.toml were 0 at run time, so that row shows $0.0000 (set afterwards: commit e6b0db7). Default-model prices on OpenRouter 2026-12-17 (per 1M tokens): gemma-4-26b-a4b-it $0.0765 in, $0.2295 out; qwen3-embedding-8b $0.01. The practice run is roughly $0.003.
- **Changes against the spec (for the PM):** (1) Environment is a venv, as in Project 1, not the dev container. SPEC step 0 says "dev container, as in Project 1", but Project 1 used a venv; CLAUDE.md rule on the dev container should change to match. Docker and VS Code are a later learning step. (2) Template cleanup done early, with owner permission.
- **Proposed next step:** commit step 0 after owner yes; then step 1 (`tools/leak_check.py`).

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
