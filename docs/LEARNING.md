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
