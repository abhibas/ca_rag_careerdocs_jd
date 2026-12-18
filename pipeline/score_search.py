"""Milestone 2: Search. Scoring the search.

This file scores one search: did it find the places where your questions
file says the answer is?

`python run_eval.py` calls retrieval_scores for every question that has
sources, and averages the results into the recall and precision columns
of results.csv.
"""

from helpers.shapes import Chunk, Source


def retrieval_scores(found: list[Chunk], expected: list[Source]) -> tuple[float | None, float | None]:
    """Score one search: return (recall, precision), each between 0 and 1.

    `found` is what search returned. `expected` is where your questions file
    says the answer is. A chunk counts as relevant when it comes from an
    expected file and the expected page is inside the chunk's pages
    (from chunk.first_page to chunk.last_page).

    Recall: of the expected places, what share did the search find?
    Precision: of the chunks the search returned, what share were relevant?

    If the search returned nothing, precision is 0.

    A question with no expected sources (the documents cannot answer it) has
    nothing to find, so it returns (None, None) and is left out of the
    averages.

    Pages: an expected place is a file and a page, or a run of pages (a
    Source with first_page and last_page). A chunk covers it when the chunk's
    pages overlap the expected pages.
    """
    if not expected:
        return None, None

    def covers(chunk: Chunk, place: Source) -> bool:
        last = place.last_page or place.first_page
        return (chunk.source == place.source
                and chunk.first_page <= last and place.first_page <= chunk.last_page)

    found_places = sum(1 for place in expected if any(covers(chunk, place) for chunk in found))
    relevant_chunks = sum(1 for chunk in found if any(covers(chunk, place) for place in expected))
    recall = found_places / len(expected)
    precision = relevant_chunks / len(found) if found else 0.0
    return recall, precision
