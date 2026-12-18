"""Row 1b: Pinecone keyword search alone (D34), scored like every other search row.

    python tools/keyword_row_pinecone.py            (Row 1b)
    python tools/keyword_row_pinecone.py --meaning  (Row 2 tables; 13 embeddings)

Calls pinecone_calls.search_by_keyword(question, top_k) for each question in
the questions file, scores with retrieval_scores, and prints the tables for
docs/search_rows.md. It makes no model or embedding calls (it reads the index
built by build_index.py). It does not touch results.csv.

Also reused by tools/phrase_in_chunk.py (table printer `print_row`).
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from helpers import config, models, pinecone_calls  # noqa: E402
from helpers.questions import load_questions  # noqa: E402
from helpers.reading import find_documents  # noqa: E402
from pipeline.score_search import retrieval_scores  # noqa: E402
from tools.keyword_row import KINDS, kind_of  # noqa: E402


def load():
    settings = config.settings
    documents = {path.name for path in find_documents(config.ROOT / settings.documents_folder)}
    return load_questions(config.ROOT / settings.questions_file, known_files=documents), settings.top_k


def print_row(questions, found_by_id, k):
    """Print the per-question table, the per-kind table and the duplicate share."""
    print("| id | kind | expected | found (top " + str(k) + ") | recall | precision | duplicate slots |")
    print("|---|---|---|---|---|---|---|")
    by_kind = defaultdict(list)
    all_scores = []
    duplicate_slots = total_slots = 0
    for question in questions:
        found = found_by_id[question.id]
        recall, precision = retrieval_scores(found, question.sources)
        texts = Counter(chunk.text for chunk in found)
        duplicates = sum(1 for chunk in found if texts[chunk.text] > 1)
        duplicate_slots += duplicates
        total_slots += len(found)
        kind = kind_of(question.notes)
        expected = ", ".join(source.where() for source in question.sources) or "none"
        got = ", ".join(chunk.where() for chunk in found) or "nothing"
        if recall is None:
            print(f"| {question.id} | {kind} | {expected} | {got} | n/a | n/a | {duplicates} |")
        else:
            print(f"| {question.id} | {kind} | {expected} | {got} | {recall:.2f} | {precision:.2f} | {duplicates} |")
            by_kind[kind].append((recall, precision))
            all_scores.append((recall, precision))
    print("\n| kind | questions | average recall | average precision |")
    print("|---|---|---|---|")
    for kind in KINDS:
        rows = by_kind.get(kind, [])
        if rows:
            print(f"| {kind} | {len(rows)} | {sum(r for r, p in rows) / len(rows):.2f} | "
                  f"{sum(p for r, p in rows) / len(rows):.2f} |")
    count = len(all_scores)
    print(f"| all scored questions | {count} | {sum(r for r, p in all_scores) / count:.2f} | "
          f"{sum(p for r, p in all_scores) / count:.2f} |")
    print(f"\nDuplicate share: {duplicate_slots} of {total_slots} returned slots hold text identical to another "
          f"slot in the same top {k} ({duplicate_slots / total_slots:.0%}).")


def main() -> None:
    questions, k = load()
    if "--meaning" in sys.argv:  # Row 2 tables: 13 question embeddings, no chat calls
        from pipeline import retrieve
        found = {question.id: retrieve.search_by_meaning(question.question, k) for question in questions}
        print(f"Row 2: meaning search, top_k {k}\n")
    else:
        found = {question.id: pinecone_calls.search_by_keyword(question.question, k) for question in questions}
        print(f"Row 1b: Pinecone keyword search alone, top_k {k}\n")
    print_row(questions, found, k)
    print(f"Model calls made by this script: {sum(models.requests.values())}")


if __name__ == "__main__":
    main()
