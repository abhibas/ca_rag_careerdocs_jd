"""Gate check before a push: nothing private may be in the public repo.

    python tools/leak_check.py

Run it before the first push, before every later push, and after any change
to results.csv or runs/. Exit 0 = clean, exit 1 = at least one failure.
Requirements: docs/leak_check_requirements.md.

It checks every file git knows about (tracked, staged, or new and not
ignored). It prints the rule, the file and the line only. It never prints
the text that matched, so the output is safe to paste anywhere.

Options (used by the self-test; normal runs need none):
    --root PATH    the repo to check (default: the repo this file is in)
    --terms PATH   the private terms file (default: tools/leak_terms.local)
"""

import argparse
import csv
import re
import subprocess
import sys
import tomllib
from pathlib import Path

from pypdf import PdfReader

# Rule 1: things shaped like keys.
KEY_PREFIXES = re.compile(r"(?:sk-|pcsk_|ghp_|AIza)[A-Za-z0-9_\-]{16,}")
LONG_TOKEN = re.compile(r"(?=[A-Za-z0-9_\-]*\d)(?=[A-Za-z0-9_\-]*[A-Za-z])[A-Za-z0-9_\-]{40,}")
ASSIGNMENT = re.compile(r"\b[A-Z][A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)\s*[=:]\s*[\"']?([^\s\"',()<>$]{16,})")
PLACEHOLDER = re.compile(r"(?i)your|example|placeholder|xxxx|\.\.\.|changeme|fake")

# Rule 3: file-name words. A name is split into words on anything that is not a letter or digit.
BAD_NAME_WORDS = {"key", "keys", "answer", "answers", "mapping", "manifest", "posting", "gold", "brief",
                  "followup", "word"}
# Names the project itself uses (CLAUDE.md), so they are allowed.
ALLOWED_NAMES = {"pipeline/score_answers.py", "docs/key_fixes.md", "documents/short_answers.txt"}
WORD_FILES = {".doc", ".docx"}

# Rule 4: the question file's fixed columns.
QUESTION_COLUMNS = ["id", "question", "expected_answer", "expected_phrase", "sources", "notes"]


def git_files(root: Path) -> list[str]:
    """Tracked files, staged files, and new files that are not ignored."""
    def run(*args):
        out = subprocess.run(["git", "-C", str(root), *args], capture_output=True, text=True, check=True).stdout
        return [line for line in out.split("\0") if line]
    names = set(run("ls-files", "-z")) | set(run("diff", "--cached", "--name-only", "-z"))
    names |= set(run("ls-files", "-z", "--others", "--exclude-standard"))
    return sorted(name for name in names if (root / name).is_file())


def read_terms(path: Path, problems: list) -> list[str]:
    if not path.is_file():
        problems.append((2, str(path.name), 0, "terms file is missing"))
        return []
    terms = [line.strip().lower() for line in path.read_text(errors="ignore").splitlines() if line.strip()]
    if not terms:
        problems.append((2, str(path.name), 0, "terms file is empty"))
    return terms


def text_lines(path: Path):
    """Yield (line_number, text) for a file; for a PDF, the number is the page."""
    if path.suffix.lower() == ".pdf":
        for number, page in enumerate(PdfReader(path).pages, start=1):
            yield number, page.extract_text() or ""
        return
    data = path.read_bytes()
    if b"\0" in data[:8000]:
        return  # a binary file we cannot read as text
    for number, line in enumerate(data.decode("utf-8", errors="ignore").splitlines(), start=1):
        yield number, line


def check(root: Path, terms_path: Path) -> list[tuple]:
    problems: list[tuple] = []  # (rule, file, line, short reason)
    terms = read_terms(terms_path, problems)
    # The terms file holds the terms by design, so it is never scanned itself.
    files = [name for name in git_files(root) if (root / name).resolve() != terms_path.resolve()]

    for name in files:
        path = root / name
        lowered = name.lower()

        # Rule 1: .env must not be tracked or staged.
        if Path(name).name.startswith(".env") and Path(name).name != ".env.example":
            problems.append((1, name, 0, "an .env file is in the repo"))

        # Rule 3: forbidden file names.
        if name not in ALLOWED_NAMES:
            words = set(re.split(r"[^a-z0-9]+", lowered))
            if words & BAD_NAME_WORDS or path.suffix.lower() in WORD_FILES:
                problems.append((3, name, 0, "forbidden file name"))

        # Rule 2, file name part.
        if any(term in lowered for term in terms):
            problems.append((2, name, 0, "private term in the file name"))

        # Rules 1 and 2 in the text.
        try:
            for number, line in text_lines(path):
                lower_line = line.lower()
                if any(term in lower_line for term in terms):
                    problems.append((2, name, number, "private term in the text"))
                if name == "tools/leak_check.py":
                    continue  # this file holds the patterns, not secrets
                if KEY_PREFIXES.search(line) or LONG_TOKEN.search(line):
                    problems.append((1, name, number, "key-shaped string"))
                for match in ASSIGNMENT.finditer(line):
                    if not PLACEHOLDER.search(match.group(1)):
                        problems.append((1, name, number, "KEY=value with a real-looking value"))
        except Exception as error:  # a file we cannot read is a file we cannot vouch for
            problems.append((2, name, 0, f"could not be read ({type(error).__name__})"))

    problems += rule_4(root, files)
    return problems


def rule_4(root: Path, files: list[str]) -> list[tuple]:
    problems = []
    questions = [name for name in files if name.endswith(".csv") and "question" in Path(name).name.lower()]
    for name in questions:
        with open(root / name, newline="", encoding="utf-8", errors="ignore") as file:
            header = next(csv.reader(file), [])
        if header != QUESTION_COLUMNS:
            problems.append((4, name, 1, "question file does not have the six fixed columns"))

    expected_file = root / "tools" / "expected_documents.txt"
    if not expected_file.is_file():
        print("RULE 4 NOT ENFORCED YET: expected_documents.txt missing")
        return problems

    expected = {line.strip() for line in expected_file.read_text().splitlines() if line.strip()}
    folder = "documents"
    try:
        folder = tomllib.loads((root / "settings.toml").read_text())["documents_folder"]
    except Exception:
        pass
    # .gitkeep is the template's empty-folder placeholder, not a document.
    found = {Path(name).name for name in files
             if Path(name).parent.as_posix() == folder and Path(name).name != ".gitkeep"}
    if found != expected:
        problems.append((4, folder + "/", 0, f"documents differ from expected_documents.txt "
                                              f"({len(found - expected)} extra, {len(expected - found)} missing)"))
    final_questions = root / "questions.csv"
    if final_questions.is_file():
        with open(final_questions, newline="", encoding="utf-8", errors="ignore") as file:
            rows = sum(1 for _ in csv.reader(file)) - 1
        if rows != 13:
            problems.append((4, "questions.csv", 0, f"{rows} rows, expected 13"))
    return problems


def main() -> int:
    here = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="Check the repo for leaks before a push.")
    parser.add_argument("--root", type=Path, default=here.parent)
    parser.add_argument("--terms", type=Path, default=None)
    args = parser.parse_args()
    root = args.root.resolve()
    terms = args.terms or root / "tools" / "leak_terms.local"

    problems = check(root, terms)
    for rule, name, line, reason in sorted(set(problems)):
        where = f"{name}:{line}" if line else name
        print(f"FAIL rule {rule}: {where} ({reason})")
    if problems:
        print(f"leak_check: {len(set(problems))} problem(s). Do not push.")
        return 1
    print("leak_check: clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
