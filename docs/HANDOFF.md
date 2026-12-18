# HANDOFF

Update before ending any chat.

## Current state
2026-12-17: Repo runs in a venv (.venv, Python 3.13.7). Keys are in .env (ignored). Starter pipeline works end to end on the sample set: 56 chunks indexed, one `practice-baseline` row in results.csv. No pipeline code built yet. Step 0 changes are not committed.

## Spec version
SPEC v0.6

## Last step done
Step 5 (scoring and Row 1) built and checked: Row 1 in docs/search_rows.md (recall 0.55, precision 0.16 over 11 scored questions); retrieval_scores built; table pages frozen in page_cache/. Awaiting commit approval and the owner's explain-back. Nothing pushed. build_index.py not run.

## Next step
Owner answers the step 5 explain-back (what can keyword search do that meaning cannot?), then commit. Then the PM's step 6 work order. Do not start step 6.

## Open items
- PM: change "dev container" to "venv" in SPEC step 0 and CLAUDE.md.
- Owner wants the actual provider and model logged per model call. helpers/ is off limits by rule; needs PM or owner approval, or a sidecar in tools/.
- Remaining template stubs (README, WRITEUP, sample_questions.csv, parking PDF) are replaced in steps G and 14.

- Post-class learning topic (owner request): automatic page routing at ingestion (score pages for scans, number-heavy short lines, no sentence punctuation, layout-tool table detection; compare with plain text; cache by fingerprint). Not in the class scope.

## How to resume
Read CLAUDE.md, docs/SPEC.md, the latest work order, then the top entry of docs/working_log.md.
