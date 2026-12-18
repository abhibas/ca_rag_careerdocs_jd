"""ADVISORY answer-in-chunk count (D33). It never replaces recall in results.csv.

    python tools/phrase_in_chunk.py

For each answerable question: does ANY of the top-k chunks contain the
expected_phrase (exact text, capital letters ignored, as the class answer check
uses it)? Reported for Row 1 (BM25, local), Row 1b (Pinecone keyword) and Row 2
(meaning). A question with no expected place is n/a.

Calls: 13 question embeddings for Row 2 (and 0 chat calls). Row 1 and Row 1b
make none. Prints a question-by-question table with recall by page (R) and
answer-in-chunk (A) for each row.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from helpers import models, pinecone_calls  # noqa: E402
from pipeline import retrieve  # noqa: E402
from pipeline.score_search import retrieval_scores  # noqa: E402
from tools.keyword_row import BM25, build_chunks, kind_of  # noqa: E402
from tools.keyword_row_pinecone import load  # noqa: E402


def has_phrase(chunks, phrase: str) -> bool:
    return any(phrase.lower() in chunk.text.lower() for chunk in chunks)


def main_row3() -> None:
    """Row 3 only (hybrid): 13 question embeddings, 0 chat calls. Rows 1, 1b, 2 come from step 6."""
    questions, k = load()
    print("ADVISORY: answer-in-chunk is not recall and is not in results.csv.\n")
    print("| id | kind | R3 page | R3 answer |")
    print("|---|---|---|---|")
    page = answer = scored = 0
    for question in questions:
        found = retrieve.search_improved(question.question, k)
        recall = retrieval_scores(found, question.sources)[0]
        has = has_phrase(found, question.expected_phrase) if question.sources else None
        if question.sources:
            scored += 1
            page += 1 if recall and recall > 0 else 0
            answer += 1 if has else 0
        print(f"| {question.id} | {kind_of(question.notes)} | {'n/a' if recall is None else f'{recall:.0f}'} | {'n/a' if has is None else ('yes' if has else 'no')} |")
    print(f"\nRow 3: right page {page} of {scored}; answer phrase in a top-{k} chunk {answer} of {scored}")
    print(f"Embedding and chat requests made by this script: {dict(models.requests)}")


def main() -> None:
    if "--row3" in sys.argv:
        return main_row3()
    questions, k = load()
    bm25 = BM25(build_chunks())
    rows = {
        "Row 1": lambda q: bm25.top(q, k),
        "Row 1b": lambda q: pinecone_calls.search_by_keyword(q, k),
        "Row 2": lambda q: retrieve.search_by_meaning(q, k),
    }
    answers = {name: {} for name in rows}
    recalls = {name: {} for name in rows}
    for question in questions:
        for name, search in rows.items():
            found = search(question.question)
            recalls[name][question.id] = retrieval_scores(found, question.sources)[0]
            answers[name][question.id] = has_phrase(found, question.expected_phrase) if question.sources else None

    def cell(value):
        return "n/a" if value is None else ("yes" if value is True else "no" if value is False else f"{value:.0f}")

    print("ADVISORY: answer-in-chunk is not recall and is not in results.csv.\n")
    print("| id | kind | R1 page | R1 answer | R1b page | R1b answer | R2 page | R2 answer |")
    print("|---|---|---|---|---|---|---|---|")
    for question in questions:
        parts = []
        for name in rows:
            parts += [cell(recalls[name][question.id]), cell(answers[name][question.id])]
        print(f"| {question.id} | {kind_of(question.notes)} | " + " | ".join(parts) + " |")
    print()
    for name in rows:
        scored = [q.id for q in questions if q.sources]
        page = sum(1 for i in scored if recalls[name][i] and recalls[name][i] > 0)
        answer = sum(1 for i in scored if answers[name][i])
        print(f"{name}: right page {page} of {len(scored)}; answer phrase in a top-{k} chunk {answer} of {len(scored)}")
    print(f"\nEmbedding and chat requests made by this script: {dict(models.requests)}")


if __name__ == "__main__":
    main()
