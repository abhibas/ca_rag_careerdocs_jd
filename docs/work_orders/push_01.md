# Work order: push 1 (first push to the public repo, after M1). Optional until the owner says yes.
Spec: SPEC section 9 (the owner approves every push); D31 (milestone pushes). Model suggestion: Sonnet, low effort. Not a numbered step: it does not replace step 5.

## Goal
The public repo gets its first push safely: the leak check passes on the files **and on the whole commit history**, the owner sees exactly what will be published, and only then does the push happen.

## Why history matters (say it in plain words)
A secret or forbidden term removed from the files is still visible in old commits once the repo is public. The current check scans the working files; this push needs a history scan too.

## Do, in order
1. Local tag `pre-push1`. Show `git remote -v`, `git branch --show-current`, `git status --short` and what the remote already holds (`git ls-remote origin`; say if it only holds the template's first commit).
2. Extend `tools/leak_check.py` with `--history`: scan every commit reachable from HEAD (file names and file text, including `.env`-shaped files, key-shaped strings and the terms in `tools/leak_terms.local`). Report rule, commit hash and file only; never print a term or secret. Test it on a temporary repo with a planted bad commit that was later removed: it must still fail. Missing or empty terms file fails.
3. Run `python tools/leak_check.py` and `python tools/leak_check.py --history`. Expect both exit 0 and no NOT ENFORCED line.
4. Show the owner what would be published: number of commits to push, `git diff --stat origin/<branch>..HEAD | tail -5`, the list of top-level files and folders, and the rows in `results.csv` (labelled practice or not). Ask: "Push, yes or no?" Stop and wait.
5. Only after a clear yes: `git push` (no force, no tags unless asked). Report the result. The owner opens the GitHub page and checks it.
6. Log in `docs/working_log.md` and `docs/HANDOFF.md`. Commit the leak-check change after the owner's yes (explicit paths).

## Files you may touch
`tools/leak_check.py`, `docs/working_log.md`, `docs/HANDOFF.md`. Nothing else.

## Acceptance
- `--history` fails on the planted-and-removed commit and passes on the repo.
- Both leak check runs exit 0 without NOT ENFORCED lines.
- The owner has seen the publish summary and said yes before the push; nothing was force-pushed.

## Out of scope
Rewriting history (if the history scan fails, stop and report: the owner and PM decide), pushing tags, deploying, editing documents or questions, any other step.

## Stop point
After the push report. Do not start step 5 unless the owner has asked.


## Update 2026-12-18 (PM, D31 clarified): push through the M1 commit only
Do not push HEAD. M1 ends at commit **d549110** ("Step 4 learning entry and review questions"). Push exactly that: `git push origin d549110:main` (no force, no tags). Steps 5 and later stay local until their own milestone. Run `python tools/leak_check.py` and `python tools/leak_check.py --history` first (history scan already built and tested); commit the leak-check change locally first with the owner's yes. Show the owner the commits and files that d549110 contains (`git log --oneline origin/main..d549110`, `git diff --stat 41b748a d549110`) and ask "Push, yes or no?".
