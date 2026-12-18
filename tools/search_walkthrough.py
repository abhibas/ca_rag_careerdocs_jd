"""Walk through how a search is scored, and compare two keyword searches on the same chunks.

    python tools/search_walkthrough.py            # the comparison table and the examples A01 and A07
    python tools/search_walkthrough.py A03 A09    # choose other questions

For each question it shows what each search returned, which returned chunks
count as relevant, and the recall and precision arithmetic.

The two searches, both run locally on the same chunks, with no model, embedding or Pinecone calls:
  BM25           tools/keyword_row.py (rare words count more; long chunks are discounted)
  shared words   the starter's search (pipeline/retrieve.py): how many of the question's
                 space-separated words a chunk contains, ties broken by chunk order.
                 The starter reads its chunks from Pinecone; here the same chunks are read locally.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import keyword_row  # noqa: E402
from helpers import config  # noqa: E402
from helpers.questions import load_questions  # noqa: E402
from helpers.reading import find_documents  # noqa: E402
from pipeline.score_search import retrieval_scores  # noqa: E402


def shared_words(chunks, question: str, k: int):
    wanted = set(question.lower().split())
    scored = sorted(((len(wanted & set(chunk.text.lower().split())), index) for index, chunk in enumerate(chunks)),
                    key=lambda pair: (-pair[0], pair[1]))
    return [chunks[index] for score, index in scored[:k]]


def relevant(chunk, expected) -> bool:
    return any(chunk.source == place.source and chunk.first_page <= (place.last_page or place.first_page)
               and place.first_page <= chunk.last_page for place in expected)


def show(name: str, found, question) -> None:
    recall, precision = retrieval_scores(found, question.sources)
    hits = sum(relevant(chunk, question.sources) for chunk in found)
    print(f"  {name}: recall {recall:.2f} ({sum(any(relevant(c, [p]) for c in found) for p in question.sources)} of "
          f"{len(question.sources)} expected places found), precision {precision:.2f} ({hits} of {len(found)} returned chunks relevant)")
    for chunk in found:
        mark = "RELEVANT" if relevant(chunk, question.sources) else "        "
        print(f"     {mark} {chunk.where():32s} {' '.join(chunk.text.split())[:80]}")


def main() -> None:
    settings = config.settings
    chunks = keyword_row.build_chunks()
    documents = {path.name for path in find_documents(config.ROOT / settings.documents_folder)}
    questions = {q.id: q for q in load_questions(config.ROOT / settings.questions_file, known_files=documents)}
    bm25 = keyword_row.BM25(chunks)
    k = settings.top_k

    print("| id | kind | BM25 recall / precision | shared words recall / precision |")
    print("|---|---|---|---|")
    totals = {"bm25": [0, 0, 0], "shared": [0, 0, 0]}
    for question in questions.values():
        if not question.sources:
            continue
        a = retrieval_scores(bm25.top(question.question, k), question.sources)
        b = retrieval_scores(shared_words(chunks, question.question, k), question.sources)
        print(f"| {question.id} | {keyword_row.kind_of(question.notes)} | {a[0]:.2f} / {a[1]:.2f} | {b[0]:.2f} / {b[1]:.2f} |")
        for key, (r, p) in (("bm25", a), ("shared", b)):
            totals[key][0] += r
            totals[key][1] += p
            totals[key][2] += 1
    for key, label in (("bm25", "BM25"), ("shared", "shared words")):
        r, p, n = totals[key]
        print(f"{label}: average recall {r / n:.2f}, average precision {p / n:.2f} over {n} scored questions")

    for qid in (sys.argv[1:] or ["A01", "A07"]):
        question = questions[qid]
        print(f"\n{qid} ({keyword_row.kind_of(question.notes)}): {question.question}")
        print("  expected place:", ", ".join(place.where() for place in question.sources), "| expected phrase:", question.expected_phrase)
        show("BM25", bm25.top(question.question, k), question)
        show("shared words", shared_words(chunks, question.question, k), question)
        holders = [c for c in chunks if relevant(c, question.sources) and question.expected_phrase
                   and question.expected_phrase.lower() in " ".join(c.text.split()).lower()]
        for chunk in holders:
            have = set(keyword_row.words(question.question)) & set(keyword_row.words(chunk.text))
            lacking = set(keyword_row.words(question.question)) - have
            print(f"  the chunk that holds the answer is {chunk.id}; question words in it: {sorted(have)}; not in it: {sorted(lacking)}")


if __name__ == "__main__":
    main()
