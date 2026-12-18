"""Milestone 1: Documents. Pipeline step 1: parse.

Parsing means getting usable text out of a file. helpers/reading.py pulls
the plain text out of each page. The two functions here make that text
better.

`python build_index.py` calls them in this order:

    read_page_with_model   only for the pages you list in settings.toml
    clean_pages            once, with all the pages

Each one starts as a simple placeholder. Replace the body of each function
and keep its name, what it takes in and what it returns, so the rest of the
project keeps working. After each change, run `python build_index.py` and
then `python run_eval.py --label "what you changed"`.
"""

import base64
import hashlib
import io
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import pypdfium2 as pdfium

from helpers import models
from helpers.shapes import Page


def read_page_with_model(pdf_path: Path, page_number: int) -> str:
    """Read one PDF page by showing it to an AI model, and return the text.

    Plain text extraction scrambles tables and forms. A model that can look
    at the page as a picture can write the table out properly.

    This is only called for the pages listed under pages_to_read_with_model
    in settings.toml. That list starts empty.

    What to build:

    - Draw the page as a picture. pypdfium2 and pillow do this; they are in
      requirements.txt and are already installed. page_number is 1 for the
      first page, and pypdfium2 counts from 0.
    - Send the picture to the chat model with models.chat, in the same
      message as your instructions. Ask for all the text on the page as
      Markdown, with every table as a Markdown table: one row per line,
      with | between the cells.
    - A full page is longer than a chat answer. models.chat cuts a reply
      off at max_reply_tokens in settings.toml unless you pass a larger
      limit, like this: models.chat(messages, max_tokens=3000)
    - Return the text of the reply.

    The chat model has to accept pictures; not every model does. If yours
    doesn't, choose one that does: python setup_check.py --switch

    How it works: draw the page as a picture (pypdfium2, saved as PNG with
    pillow), send the picture and an instruction to the chat model in one
    message, and return the text of the reply.

    The reply is saved in page_cache/ the first time and reused after that
    (see _cache_file), so every run, and every search row, uses identical text.
    """
    cache_file = _cache_file(pdf_path, page_number)
    if cache_file.exists():
        return cache_file.read_text(encoding="utf-8")
    pdf = pdfium.PdfDocument(str(pdf_path))
    picture = pdf[page_number - 1].render(scale=2).to_pil()  # scale 2 is about 144 dots per inch
    buffer = io.BytesIO()
    picture.save(buffer, format="PNG")
    encoded = base64.b64encode(buffer.getvalue()).decode()
    messages = [{"role": "user", "content": [
        {"type": "text", "text": READ_PAGE_INSTRUCTION},
        {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{encoded}"}},
    ]}]
    text = _strip_empty_header(models.chat(messages, max_tokens=3000).strip())
    cache_file.parent.mkdir(exist_ok=True)
    cache_file.write_text(text, encoding="utf-8")
    return text


READ_PAGE_VERSION = "v1"  # change this when READ_PAGE_INSTRUCTION changes, so old saved pages are not reused
CACHE_FOLDER = Path(__file__).resolve().parent.parent / "page_cache"


def _cache_file(pdf_path: Path, page_number: int) -> Path:
    """Where the model's text for one page is kept: file name, page, PDF fingerprint and instruction version."""
    fingerprint = hashlib.sha256(Path(pdf_path).read_bytes()).hexdigest()[:8]
    return CACHE_FOLDER / f"{Path(pdf_path).stem}-p{page_number}-{fingerprint}-{READ_PAGE_VERSION}.md"


def _strip_empty_header(text: str) -> str:
    """Remove a table header row whose cells are all empty, and the separator line under it.

    The model sometimes writes one at the top of a page where a table continues from the page before.
    """
    lines = text.splitlines()
    kept, i = [], 0
    while i < len(lines):
        cells = [cell.strip() for cell in lines[i].strip().strip("|").split("|")]
        if lines[i].strip().startswith("|") and not any(cells):
            i += 1
            if i < len(lines) and re.fullmatch(r"[|\s:\-]+", lines[i]):
                i += 1  # the separator line under the empty header
            continue
        kept.append(lines[i])
        i += 1
    return "\n".join(kept)


READ_PAGE_INSTRUCTION = (
    "Write out all the text on this page exactly as it appears, as Markdown. "
    "Write every table as a Markdown table: one row per line, with | between the cells, "
    "and a header separator line. Keep each table row on a single line, even if it wraps on the page. "
    "Every table row must start with | and end with |. This includes rows of a table that "
    "continues from the previous page and has no header on this page: write those rows the same way, "
    "and do not invent a header. "
    "Do not add comments, and do not leave anything out or change any number."
)


def clean_pages(pages: list[Page]) -> list[Page]:
    """Tidy up the text of every page before it is cut into chunks.

    Real documents repeat things on every page that are not part of the
    content: a title at the top, a page number at the bottom. Left in,
    they end up in the middle of your chunks. This function gets all the
    pages at once, so it can see what repeats from page to page.

    Return the same pages, in the same order, with their text cleaned.

    What to remove:

    - Lines that repeat at the top or bottom of the pages of one document,
      such as a title or a footer.
    - Page numbers. "Page 2 of 6" and "Page 3 of 6" are the same line with
      a different number.
    - Runs of one-letter lines. Text printed in a circle, such as a seal or
      a logo, comes out one letter per line.

    Keep everything else. A line that appears on only a few pages, in the
    middle of the page, is content.

    How it decides (plain rules, so each removal can be explained):

    1. Page numbers: a line that is only "Page 3", "Page 3 of 6" or "3 of 6".
       A bare number such as "3" or "- 3 -" counts only as the first or last
       line of a page, because a number alone in the middle may be table data.
    2. Runs of one-letter lines: five or more in a row (a seal or logo).
    3. Header or footer: a line in the first two or last two lines of a page,
       the same on at least three quarters of the pages of one document (and
       at least three pages), short, and not ending like a sentence. The last
       two conditions protect a body paragraph that happens to repeat.
    Only lines that match are removed. Everything else, including any other
    repeated line, stays.
    """
    by_document: dict[str, list[Page]] = defaultdict(list)
    for page in pages:
        by_document[page.source].append(page)

    repeated: dict[str, set[str]] = {}
    for source, document in by_document.items():
        repeated[source] = _repeated_edge_lines(document)

    cleaned = []
    for page in pages:
        lines = page.text.splitlines()
        filled = [i for i, line in enumerate(lines) if line.strip()]
        edges = set(filled[:2]) | set(filled[-2:])
        drop = set()
        for i in filled:
            text = lines[i].strip()
            if PAGE_NUMBER_ANYWHERE.fullmatch(text):
                drop.add(i)
            elif i in (filled[0], filled[-1]) and PAGE_NUMBER_AT_EDGE.fullmatch(text):
                drop.add(i)
            elif i in edges and _normal(text) in repeated[page.source]:
                drop.add(i)
        drop |= _one_letter_runs(lines)
        kept = [line for i, line in enumerate(lines) if i not in drop]
        cleaned.append(Page(source=page.source, page=page.page, text="\n".join(kept)))
    return cleaned


PAGE_NUMBER_ANYWHERE = re.compile(r"(?i)page\s+\d+(\s+(of|/)\s+\d+)?|\d+\s+of\s+\d+")
PAGE_NUMBER_AT_EDGE = re.compile(r"[-–—]?\s*\d{1,4}\s*[-–—]?")
MIN_PAGES = 3          # a line cannot be shown to repeat on fewer pages than this
SHARE_OF_PAGES = 0.75  # how many pages must show the line
MAX_HEADER_LENGTH = 60
ONE_LETTER_RUN = 5


def _normal(line: str) -> str:
    """The line with digits blurred and spaces tidied, so "Draft 2" and "Draft 3" compare equal."""
    return re.sub(r"\d+", "#", " ".join(line.split()))


def _repeated_edge_lines(document: list[Page]) -> set[str]:
    """Short, non-sentence lines found in the first or last two lines of most pages of one document."""
    if len(document) < MIN_PAGES:
        return set()
    seen = Counter()
    for page in document:
        lines = [line.strip() for line in page.text.splitlines() if line.strip()]
        seen.update({_normal(line) for line in lines[:2] + lines[-2:]})
    needed = max(MIN_PAGES, math.ceil(SHARE_OF_PAGES * len(document)))
    return {line for line, count in seen.items()
            if count >= needed and len(line) <= MAX_HEADER_LENGTH and not line.endswith((".", "!", "?", ":", ";"))}


def _one_letter_runs(lines: list[str]) -> set[int]:
    """Positions of lines that sit in a run of ONE_LETTER_RUN or more single-character lines."""
    drop, run = set(), []
    for i, line in enumerate(lines + [""]):
        if len(line.strip()) == 1:
            run.append(i)
            continue
        if len(run) >= ONE_LETTER_RUN:
            drop |= set(run)
        run = []
    return drop
