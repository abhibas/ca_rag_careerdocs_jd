# HANDOFF

Update before ending any chat.

## Current state
2026-12-17: Repo runs in a venv (.venv, Python 3.13.7). Keys are in .env (ignored). Starter pipeline works end to end on the sample set: 56 chunks indexed, one `practice-baseline` row in results.csv. No pipeline code built yet. Step 0 changes are not committed.

## Spec version
SPEC v0.6

## Last step done
Step 4 (read a table page with a model) committed and the explain-back answered. Learning and review-question entries written, awaiting commit approval. Nothing pushed.

## Next step
Wait for the PM: step 5 (keyword BM25 baseline row) work order. Do not start step 5 without it.

## Open items
- PM: change "dev container" to "venv" in SPEC step 0 and CLAUDE.md.
- Owner wants the actual provider and model logged per model call. helpers/ is off limits by rule; needs PM or owner approval, or a sidecar in tools/.
- Remaining template stubs (README, WRITEUP, sample_questions.csv, parking PDF) are replaced in steps G and 14.

- Post-class learning topic (owner request): automatic page routing at ingestion (score pages for scans, number-heavy short lines, no sentence punctuation, layout-tool table detection; compare with plain text; cache by fingerprint). Not in the class scope.

## How to resume
Read CLAUDE.md, docs/SPEC.md, the latest work order, then the top entry of docs/working_log.md.
