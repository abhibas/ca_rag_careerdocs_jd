"""Milestone 1: Documents. Pipeline step 2: chunk.

This file cuts the pages of your documents into chunks: pieces small
enough to search and to give to the model.

`python build_index.py` calls chunk_pages once, with all the pages, after
they have been cleaned in pipeline/parse.py.

chunk_pages starts as a simple placeholder. Replace its body and keep its
name, what it takes in and what it returns, so the rest of the project
keeps working. After each change, run `python build_index.py` and then
`python run_eval.py --label "what you changed"`.
"""

import re
from dataclasses import dataclass
from pathlib import Path

from helpers import config
from helpers.shapes import Chunk, Page


def chunk_pages(pages: list[Page]) -> list[Chunk]:
    """Cut the pages into chunks.

    Each chunk records the file and the pages it came from, so an answer can
    say where it was found. A chunk that begins on one page and ends on the
    next has a first_page and a last_page that differ.

    Every chunk needs an id of its own.

    What to build:

    - Cut at the end of a paragraph or a sentence, never in the middle of
      one. A blank line marks the end of a paragraph.
    - chunk_size in settings.toml is the number of characters to aim for,
      not a hard limit. A chunk can be a little longer so that a paragraph
      stays whole.
    - Keep a table in one chunk, even when it continues on the next page.
      That chunk's last_page is then the later page. A table here means
      lines that start with |, which is how a table is written in Markdown.
      Pages read with read_page_with_model in pipeline/parse.py have them.
      Plain text extraction does not mark where a table is.

    How it cuts (plain rules, so each cut can be explained):

    1. Each document is read as one continuous stream of lines, because a
       sentence or a table can run over a page break. Every line remembers
       its page, so a chunk can report its first and last page.
    2. The stream is split into units: a sentence, a bullet or heading
       line, or a whole table (a run of lines that start with |). A unit
       ends at the end of a sentence (. ! or ?), at a blank line, or where
       a bullet, heading or table starts. A line with no full stop, such as
       a heading, stays with the sentence that follows it.
    3. Whole units are packed into a chunk while the chunk stays within
       chunk_size. A unit longer than chunk_size (a table, a long
       sentence) goes in alone, whole.
    4. No overlap, and no text dropped. Ids are unique within a document.
    """
    size = config.settings.chunk_size
    by_document: dict[str, list[Page]] = {}
    for page in pages:
        by_document.setdefault(page.source, []).append(page)

    chunks = []
    for source, document in by_document.items():
        name = Path(source).stem
        for number, group in enumerate(_pack(_units(document), size)):
            chunks.append(Chunk(
                id=f"{name}-p{group[0].first_page}-c{number}",
                source=source,
                first_page=group[0].first_page,
                last_page=group[-1].last_page,
                text="\n".join(unit.text for unit in group),
            ))
    return chunks


SENTENCE_END = re.compile(r"""[.!?]["')\]]*$""")
SENTENCE_GAP = re.compile(r"""(?<=[.!?])\s+(?=["'(\[A-Z])""")  # a full stop, a space, then a capital
STARTS_ITEM = re.compile(r"(#|[-*\u2022]\s|\d+[.)]\s)")  # a heading, a bullet, or a numbered item


@dataclass
class Unit:
    """One sentence, bullet, heading or table, with the pages it covers."""

    text: str
    first_page: int
    last_page: int
    is_table: bool = False


def _units(document: list[Page]) -> list[Unit]:
    """Split one document into units, reading its pages as one stream."""
    units: list[Unit] = []
    current: Unit | None = None

    def close() -> None:
        nonlocal current
        if current is not None and current.text.strip():
            units.append(current)
        current = None

    for page in document:
        for line in page.text.splitlines():
            stripped = line.strip()
            if not stripped:
                close()  # a blank line ends a paragraph
            elif stripped.startswith("|"):
                if current is None or not current.is_table:
                    close()
                    current = Unit(text=stripped, first_page=page.page, last_page=page.page, is_table=True)
                else:
                    current.text += "\n" + stripped
                    current.last_page = page.page
            else:
                if current is not None and current.is_table:
                    close()  # the table has ended
                if STARTS_ITEM.match(stripped):
                    close()  # a bullet or heading starts a new unit
                for index, piece in enumerate(SENTENCE_GAP.split(stripped)):
                    if current is None:
                        current = Unit(text=piece, first_page=page.page, last_page=page.page)
                    else:
                        # The first piece of a line goes on a new line; later pieces of the same line follow a space.
                        current.text += ("\n" if index == 0 else " ") + piece
                        current.last_page = page.page
                    if SENTENCE_END.search(piece):
                        close()
    close()
    return units


def _pack(units: list[Unit], size: int) -> list[list[Unit]]:
    """Group whole units into chunks of about `size` characters."""
    groups: list[list[Unit]] = []
    group: list[Unit] = []
    length = 0
    for unit in units:
        if group and length + 1 + len(unit.text) > size:
            groups.append(group)
            group, length = [], 0
        group.append(unit)
        length += len(unit.text) + (1 if length else 0)
    if group:
        groups.append(group)
    return groups
