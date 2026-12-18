# HANDOFF

Update before ending any chat.

## Current state
2026-12-17: Repo runs in a venv (.venv, Python 3.13.7). Keys are in .env (ignored). Starter pipeline works end to end on the sample set: 56 chunks indexed, one `practice-baseline` row in results.csv. No pipeline code built yet. Step 0 changes are not committed.

## Spec version
SPEC v0.6

## Last step done
Step 3 (chunking) built and checked: 3 of 5 on check_milestone_1; 78 chunks; 11 of 11 expected phrases covered. Awaiting commit approval and the owner's explain-back. Nothing pushed.

## Next step
Owner answers the step 3 explain-back (why is chunk size a trade-off?), then commit. Then the PM's step 4 work order. Do not start step 4.

## Open items
- PM: change "dev container" to "venv" in SPEC step 0 and CLAUDE.md.
- Owner wants the actual provider and model logged per model call. helpers/ is off limits by rule; needs PM or owner approval, or a sidecar in tools/.
- Remaining template stubs (README, WRITEUP, sample_questions.csv, parking PDF) are replaced in steps G and 14.

## How to resume
Read CLAUDE.md, docs/SPEC.md, the latest work order, then the top entry of docs/working_log.md.
