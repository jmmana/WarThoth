"""Reading of every page of an invoice, whole and page by page when it has several."""

from PIL import Image
from warthoth_lab.inference.choose_consistent_reading import choose_consistent_reading
from warthoth_lab.inference.merge_page_answers import merge_page_answers
from warthoth_lab.inference.parse_model_json import parse_model_json

from .page_reader import PageReader


def read_invoice_answer(reader: PageReader, images: list[Image.Image], prompt: str) -> tuple[dict | None, str, bool]:
    """Return the answer, or None when unreadable, with the raw text of the whole reading and whether it was cut.

    v0.2 skips lines of long invoices when it sees all the pages at once, and invents some on pages without a table
    when it sees them one by one, so the reading whose arithmetic agrees is kept.
    """
    raw_text, is_cut = reader.read_pages(images, prompt)
    whole = parse_model_json(raw_text)
    if len(images) == 1 or not reader.is_standard:
        return whole, raw_text, is_cut
    pages = [reader.read_pages([image], prompt) for image in images]
    answers = [None if page.is_cut else parse_model_json(page.raw_text) for page in pages]
    # A page that cannot be read would leave a hole, so the pages count only when all of them are complete.
    if None in answers:
        return whole, raw_text, is_cut
    joined = merge_page_answers(answers)
    return choose_consistent_reading(None if is_cut else whole, joined), raw_text, False
