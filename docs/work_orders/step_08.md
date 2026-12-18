# Work order: step 8 (M3a: answer prompt, JSON reply with verdict tag, read_reply V0 and V1, one retry)
Spec: docs/SPEC.md v0.7, section 5 (contracts), section 6 (V0, V1) and section 9, step 8. Model: **Sonnet, low effort**; raise to medium only if the prompt wording needs several rounds (say so first). Decisions: D6 (verdict tag), D40, D41, D42 (caps).

## Goal
Make the assistant answer only from the passages it is given, name its sources, say when the documents do not cover the question, and reply in a JSON shape that code can check. Build `SYSTEM_PROMPT` and `build_prompt` (each passage labelled with file and page), `read_reply` (V0 format, V1 source real) and the one retry in `generate_answer`, all in `pipeline/generate.py`. Search stays `search_mode = "improved"` (Row 3).

## Context-first opening
Say why (the starter lets the model ignore the passages and guess; answers need to be grounded, cited and checkable), the concepts in plain words (grounding, structured reply, JSON, validation V0 and V1, why a retry is one call more per bad reply, what a verdict tag is), the numbered plan, the size and cost table below, what you cannot see. End "Plan ready: say yes." Wait.

## Reply contract (from SPEC section 5; read it)
JSON object with `answer` (text), `sources` (file and page, each from a chunk that was given) and `covered` (true or false). The answer text ends with one line `[verdict: supported|partial|missing]`. V0: the reply parses (strip code fences), all three fields have the right types, the tag is present and valid. V1: every cited source is a chunk that was given. Where the spec and the class stub differ, stop and ask. A decline (covered false) states no facts. No private data, no persona-specific facts and no answer text in the prompt: the prompt is public.

## Size, cost, writes (state to the owner; wait for yes before the eval)
- Pinecone writes: **none**. No `build_index.py`.
- Runs and their calls: `check_milestone_3` (each run: about 4 chat calls, 0 embeddings) up to 3 runs = about 12 chat calls; one `run_eval.py --label "answers-v1"` = 13 question embeddings + 13 chat calls + up to 13 retries; tests with a fake reply = 0 calls.
- **Caps (D42), counted from `runs/model_calls.csv` since tag `pre-8`: 60 embedding calls, 60 chat calls, under 0.02 USD.** One `run_eval.py` run; ask before a second. Report the real totals and which runs they came from.

## Do, in order
1. Tag `pre-8`. Run `check_milestone_1` (5 of 5) and `check_milestone_2` (5 of 5). Run `check_milestone_3` and record the before lines.
2. `build_prompt` and `SYSTEM_PROMPT`: label each passage with file and page; instruct: use only the passages, cite sources, set covered false and say so when they do not answer, end with the verdict line. Show the code and explain line by line before running.
3. `read_reply` V0 and V1 and the one retry in `generate_answer` (the retry message carries the first reply and what was wrong). If the second reply also fails, raise an error. Test the failures with a **fake reply, no network**: not JSON, a missing field, an invalid tag, a source that was not given, a good reply. Show each result.
4. Run `check_milestone_3`. Expected: build_prompt, read_reply, answer-with-sources, decline and retry pass; only the hand-scores line fails (step 9). Anything else failing: one fix attempt, then stop and report.
5. Ask the owner's yes (cost table). Run `python run_eval.py --label "answers-v1"` once. Then `python tools/leak_check.py` and `--history`.
6. Report from the run file (do not score by hand; step 9 does that): reply failures and retries (count), covered true and false counts, verdict tag counts including untagged, the two unanswerable questions: did they decline? Do not claim any answer is correct. Flag anything odd, for example a source that is a real chunk but the wrong page.
7. Working log, HANDOFF, REVIEW_QUESTIONS (7 columns), `docs/reports/step_8.md` (Code path row; findings numbered). LEARNING after the explain-back. Commit after the owner's yes, explicit paths. Stop.

## Files you may touch
`pipeline/generate.py` (`SYSTEM_PROMPT`, `build_prompt`, `read_reply`, `generate_answer`), `docs/working_log.md`, `docs/HANDOFF.md`, `docs/LEARNING.md`, `docs/REVIEW_QUESTIONS.md`, `docs/reports/step_8.md`, `results.csv` and `runs/` (written by run_eval). A test script for the fake replies may go in `tools/` (name without "answer", "key" or "mapping").

## Acceptance
- `check_milestone_3` passes except the hand-scores line; checks 1 and 2 still 5 of 5.
- Fake-reply tests show V0 and V1 failures raise and the retry fires once.
- One `answers-v1` row in results.csv; the run file shows retries, covered counts and tags.
- Calls and cost inside the caps; leak checks clean; no change to `helpers/`, `checks/`, `run_eval.py`, the search code, documents or the spec.

## Explain this back
What does the retry add and cost?

## Out of scope
Hand scoring (step 9), code checks V3 to V5 (step 10), the judge (step 12), changing search or chunking, any push.

## Stop point
After the report and the explain-back. Do not start step 9.
