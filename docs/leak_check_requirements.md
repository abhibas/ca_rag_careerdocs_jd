# Leak check: what `tools/leak_check.py` must do (step 1)

The repo is public, and `results.csv` and `runs/` are committed by design. The check is the gate before the first push and every push after.

1. **Secrets.** Fail on key-shaped strings (for example `sk-` prefixes and long random tokens), on `KEY=value` assignments with a real value in any tracked or staged file, and if `.env` is tracked or staged.
2. **Forbidden terms from a local file.** Read terms from `tools/leak_terms.local` (one per line, untracked, supplied by the owner; never open or print it). Match case-insensitively in file names and file text, including text inside PDFs, `results.csv`, and everything under `runs/`. If the file is missing or empty, the check fails; it must never pass silently.
3. **Forbidden file names.** Fail on names like key, answer, mapping, manifest, posting, gold, brief, followup, or Word-copy folders, anywhere tracked or staged.
4. **Allowed content.** The documents folder holds only the 28 expected document names (list in `tools/expected_documents.txt`, supplied at step G). The questions file has exactly the six fixed columns and 13 rows.
5. **Safe output.** Print the rule, the file and the line number only; never print the matched secret or term. Exit non-zero on any failure, zero on a clean pass.
6. **Test the check itself.** Use a temporary terms file with a dummy term and a planted file that contains it and a fake key; the check must fail on the planted file and pass on the repo. Never commit the planted file.
7. **When.** Run before the first push, before every later push, and after any change to results or runs. The owner approves each push.
