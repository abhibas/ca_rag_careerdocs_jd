"""Row 1: keyword search (BM25) on the same chunks, scored like every other search row.

    python tools/keyword_row.py

Reads the documents the way build_index.py does (model-read pages come from
page_cache/), cuts them into chunks, ranks the chunks for each question with
BM25, keeps the top k, and scores each question with retrieval_scores.
It prints the tables for docs/search_rows.md. It makes no model, embedding or
Pinecone calls, and it does not touch results.csv.

BM25 in one paragraph: a chunk scores higher when it contains the question's
words (more often, with diminishing returns), when those words are rare across
all chunks, and when the chunk is not much longer than average. Words are
lowercase letters and digits; nothing is removed as a stop word, because the
rare-word weighting already gives "the" almost no weight. k1 = 1.5, b = 0.75.
"""

import math
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from helpers import config, models  # noqa: E402
from helpers.questions import load_questions  # noqa: E402
from helpers.reading import find_documents, read_pages  # noqa: E402
from pipeline.chunk import chunk_pages  # noqa: E402
from pipeline.parse import clean_pages, read_page_with_model  # noqa: E402
from pipeline.score_search import retrieval_scores  # noqa: E402

K1, B = 1.5, 0.75
KINDS = ["exact", "reworded", "table", "table_across_break", "conflict", "partial"]


def words(text: str) -> list[str]:
    return re.findall(r"[a-z0-9]+", text.lower())


def build_chunks():
    """The same steps as build_index.py: read, model-read pages, clean, chunk."""
    settings = config.settings
    pages = []
    for path in find_documents(config.ROOT / settings.documents_folder):
        for page in read_pages(path):
            if f"{page.source}#{page.page}" in settings.pages_to_read_with_model:
                page.text = read_page_with_model(path, page.page)  # reads page_cache/ when it exists
            pages.append(page)
    return chunk_pages(clean_pages(pages))


class BM25:
    def __init__(self, chunks):
        self.chunks = chunks
        self.counts = [Counter(words(chunk.text)) for chunk in chunks]
        self.lengths = [sum(count.values()) for count in self.counts]
        self.average = sum(self.lengths) / len(chunks)
        self.documents_with = Counter(word for count in self.counts for word in count)

    def top(self, question: str, k: int):
        scores = []
        for index, count in enumerate(self.counts):
            score = 0.0
            for word in set(words(question)):
                if word not in count:
                    continue
                n = self.documents_with[word]
                idf = math.log((len(self.chunks) - n + 0.5) / (n + 0.5) + 1)
                tf = count[word]
                score += idf * tf * (K1 + 1) / (tf + K1 * (1 - B + B * self.lengths[index] / self.average))
            scores.append((score, index))
        # best score first; the earlier chunk wins a tie, so the run is the same every time
        best = sorted(scores, key=lambda pair: (-pair[0], pair[1]))[:k]
        return [self.chunks[index] for score, index in best if score > 0]


def kind_of(notes: str) -> str:
    match = re.search(r"kind=(\w+)", notes)
    return match.group(1) if match else "?"


def main() -> None:
    settings = config.settings
    chunks = build_chunks()
    documents = {path.name for path in find_documents(config.ROOT / settings.documents_folder)}
    questions = load_questions(config.ROOT / settings.questions_file, known_files=documents)
    search = BM25(chunks)
    k = settings.top_k

    print(f"Settings: chunk_size {settings.chunk_size}, top_k {k}, {len(chunks)} chunks, BM25 k1 {K1}, b {B}\n")
    print("| id | kind | expected | found (top " + str(k) + ") | recall | precision | duplicate slots |")
    print("|---|---|---|---|---|---|---|")
    by_kind = defaultdict(list)
    all_scores = []
    duplicate_slots = total_slots = 0
    for question in questions:
        found = search.top(question.question, k)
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
            print(f"| {kind} | {len(rows)} | {sum(r for r, p in rows) / len(rows):.2f} | {sum(p for r, p in rows) / len(rows):.2f} |")
    count = len(all_scores)
    print(f"| all scored questions | {count} | {sum(r for r, p in all_scores) / count:.2f} | "
          f"{sum(p for r, p in all_scores) / count:.2f} |")
    print(f"\nDuplicate share: {duplicate_slots} of {total_slots} returned slots hold text identical to another slot "
          f"in the same top {k} ({duplicate_slots / total_slots:.0%}).")
    print(f"Model calls made by this script: {sum(models.requests.values())}")


if __name__ == "__main__":
    main()
