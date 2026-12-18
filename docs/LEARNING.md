# LEARNING

Concepts and interview answers, added after each explain-back (newest last). One entry per concept.

### Keys live in .env, not in code (step 0, 2026-12-17)
- **In plain words:** A key is a password that lets a program use a paid service. `.env` is a local file for such secrets. Code reads from it at run time, and git is told to ignore it.
- **Example from this project:** `setup_check.py` saves `LLM_API_KEY` and `PINECONE_API_KEY` in `.env`. `.gitignore` has `.env*`, and `git check-ignore -v .env` proves it.
- **Trade-off:** Safe from the repo, but each new machine needs its own `.env`, and a lost file means re-entering the keys.
- **How it can fail:** A key pasted into code or a log, a misspelled ignore rule, or `.env` committed before it was ignored (it stays in history). Check with `git check-ignore -v .env` and `git status --short` before each commit.
- **Interview question:** Where do you keep API keys, and how do you stop them reaching a public repo?
- **My answer (my own words):** "Keys are in the .env as they are private information, passwords, api's etc. By keeping in .env it is ignored from sharing to others, i.e. so it's not leaked. Putting it in code would make the key visible and open security risks."
- **A sharper version:** Add the cost: a leaked key lets anyone spend your money, and in a public repo it can be scraped within minutes. A key committed once stays in git history, so it must be revoked and replaced.
- **How it would be said in a team:** "Secrets live in the environment, not in source control."

### Test the check itself (step 1, 2026-12-17)
- **In plain words:** A check that has only ever passed proves nothing. You feed it a known bad input and confirm it fails the way you expect.
- **Example from this project:** `tools/leak_check.py` was run on a temporary repo with a planted file (dummy term, fake key, `.env`, bad file name, PDF with the term). It exited 1, named the rule and file, and printed no secret. A missing or empty terms file also fails.
- **Trade-off:** A little extra work now, for trust in the gate later. Tests only prove the cases you thought to plant.
- **How it can fail:** The check passes silently when it looks at nothing: an empty terms file, a wrong path, or an unreadable PDF. A planted test that only checks the pass case misses all of these.
- **Interview question:** How do you know a validation or gate check works?
- **My answer (my own words):** "So we know that it will fail and the response it gives. It is pumping water through the pipes to see if anything leaks in the logic."
- **A sharper version:** Add the silent-pass danger: a gate that has never been seen to fail may be failing to look. Test both sides: it fails on bad input, and it passes on clean input.
- **How it would be said in a team:** "We tested the test with a planted failure before trusting the gate."

### What a failing class check tells us (step G, 2026-12-17)
- **In plain words:** The class check for the first stage (reading documents: clean the text, cut it into chunks, read one table page through a model) has one test per piece we still have to build. A failing line before we build means "not built yet", not "something broke".
- **Example from this project:** On the real 28 documents the check passed 1 of 5 lines: the documents loaded (38 pages, 81 chunks). Four lines failed: the three unbuilt pieces, and the empty `pages_to_read_with_model` setting.
- **Trade-off:** A red check is a to-do list, but it only tells us a piece is missing, not that the plan is right.
- **How it can fail:** Reading red as "broken", or going green on the made-up test pages while the real documents still fail. Run the real-document line too.
- **Interview question:** A test suite is red at the start of a build. How do you tell expected failures from real ones?
- **My answer (my own words):** "It failed because we haven't built those pieces yet?"
- **A sharper version:** Name each red line and what builds it: cleaning (step 2), chunking (step 3), the model-read table page (step 4). Any red line outside that list is a real bug.
- **How it would be said in a team:** "Red is expected until each piece lands. Unexpected red stops the line."

## Entry template
### <Concept> (step N, date)
- **In plain words:**
- **Example from this project:**
- **Trade-off:**
- **How it can fail:**
- **Interview question:**
- **My answer (my own words):**
- **A sharper version:**
- **How it would be said in a team:**
