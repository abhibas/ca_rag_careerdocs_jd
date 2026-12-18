# PM handoff (from the engineer, 2026-12-17)

Status: step 0 done and committed (ed56627, e6b0db7), not pushed. Local tag `pre-0` exists. No work orders exist for step 1 or later; the engineer stopped here, as agreed with the owner. Spec read: v0.6.

## What happened in step 0
- Venv (`.venv`, Python 3.13.7), not the dev container. `pip install -r requirements.txt` worked; `pip check` clean.
- Keys typed by the owner through `setup_check.py`; `.env` is ignored and not in `git status`.
- `build_index.py`: 3 sample documents, 13 pages, 56 chunks, embedded and stored in Pinecone (72 s).
- `run_eval.py --label "practice-baseline"`: 18 questions, 18 chat calls, 11,153 tokens, 33 s, about $0.003. phrase_match 0.33 (5 of 15 answerable), declined_correctly 0.00 (0 of 3). Practice row, never reported.
- Template cleanup, with owner permission: removed `project_2_instructions.md` and two sample PDFs. Kept `sample_documents/parking-permit-regulations.pdf` and `sample_questions.csv`.
- `.gitignore` gained `tools/leak_terms.local` and `.venv/`. `settings.toml` prices were set (chat $0.032 in, $0.117 out, embedding $0.01 per 1M tokens, judge same as chat; OpenRouter, 2026-12-17; `:floor` picks the cheapest provider, so prices drift).

## Changes against the spec (please decide)
1. **Venv, not dev container.** SPEC step 0 says "dev container, as in Project 1", but Project 1 used a venv. CLAUDE.md rule "Run the repo in its dev container" no longer matches. The owner wants Docker and VS Code as a later learning step. Suggest: change both texts to venv.
2. **`settings.toml` edited in step 0.** It was not on the work order's file list. The owner asked for it, to get real cost tracking.

## Open questions for the PM
1. **Log the model per call (owner request).** `results.csv` already records the configured models in its `settings` column. It does not record the provider that actually answered, which matters because `:floor` can switch providers. Options:
   - (a) Small edit to `helpers/models.py` (`_send`): read the model and provider from each API response and write one line per call to a new file (for example `runs/<run>_calls.csv`). `results.csv` columns stay as they are. Simplest and most accurate.
   - (b) A sidecar in `tools/`: it cannot see individual calls without wrapping `helpers/models.py`, so it is awkward and fragile.
   The owner leans to (a) if simpler. This lifts the "do not change helpers/" rule for one file. Please approve or refuse.
2. **Work orders.** Please write `docs/work_orders/step_01.md` onward, or tell the engineer to work from the spec table.
3. **Step 1 and check 4.** `docs/leak_check_requirements.md` item 4 needs `tools/expected_documents.txt` (made at step G) and exactly 13 question rows. Today `questions.csv` is header-only and the documents are samples. Proposal: enforce check 4 only once `expected_documents.txt` exists, and print a visible `NOT ENFORCED YET` line until then. This departs slightly from "never pass silently". Alternatively, move step G before step 1.
4. **The kept parking PDF.** `checks/check_milestone_1.py` line 169 reads `sample_documents/parking-permit-regulations.pdf`. The engineer may not edit `checks/`. Deleting the PDF breaks that check; keeping it leaves a non-persona file in a public repo (CLAUDE.md says public content is the invented persona documents and question files only). Options: keep it until the milestone 1 check passes and then remove it, or allow the check to be edited, or accept the leftover file with a note. Please decide, and say when `sample_questions.csv` goes (settings.toml points at it until step G).
5. **Portfolio look.** The owner wants the public repo to read as a standalone portfolio project, not a class assignment. Please say which process files stay public (`CLAUDE.md`, `docs/work_orders/`, `LEARNING.md`, `REVIEW_QUESTIONS.md`, `HANDOFF.md`, this file) and which move or stay local, and who rewrites the README and WRITEUP stubs (the spec says step 14).
6. **Spec text slip.** Section 8 ends a line with "..", and "Project 1" is cited as the environment model in step 0 (see change 1).

## Findings the PM may want in the spec
- `generate.py` placeholder hard-codes `covered=True`, so `declined_correctly` is 0.00 until step 8's verdict tag exists. The three unanswerable questions did decline in words.
- `phrase_match` is a blunt check. q04 passed because the string `$40` appears in an answer that states the wrong fee ($50). Hand scores stay the truth (spec section 5).
- Most baseline failures look like `search` failures: wrong chunks, honest "not mentioned" answers. This is the expected shape for the word-count search; steps 5 to 7 address it.
- Keyword/BM25 stays row 1 (step 5); the starter's `shared_words` is the free baseline we already have.

## Not verified
- The provider and model in `.env` (not read, by rule); the owner reports `LLM_MODEL=google/gemma-4-26b-a4b-it:floor` and `EMBED_MODEL=qwen/qwen3-embedding-8b`. That both go through OpenRouter is assumed, not checked.
- `check_milestone_1` not run (placeholders make it fail as expected).
- No push has happened.
