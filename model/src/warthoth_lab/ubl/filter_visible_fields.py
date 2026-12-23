"""Removal of XML values that the PDF does not print."""

import copy
import re
from decimal import Decimal

from .collect_visible_dates import collect_visible_dates
from .collect_visible_numbers import collect_visible_numbers
from .is_text_visible import is_text_visible
from .is_wrapped_text_visible import is_wrapped_text_visible
from .normalize_text import normalize_text

_DATE_KEYS = ("issue_date", "due_date")
_NUMBER_KEYS = (
    "rate", "taxable_base", "amount", "quantity", "unit_price", "discount", "line_total",
    "subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total",
)
_TEXT_KEYS = ("number", "currency", "purchase_order_reference", "name", "product_code", "description", "unit",
              "printed_line_number")
_WRAPPED_KEYS = ("name", "description")


def _find_printed_tax_id(tax_id: str, normalized_text: str) -> str | None:
    """Return the tax id as far as it is printed: with check digit, without it, or None."""
    joined_text = re.sub(r"(?<=\d)[.,](?=\d{3}(?!\d))", "", normalized_text)
    joined_text = re.sub(r"(?<=\d)\s*[-–]\s*(?=\d(?!\d))", "-", joined_text)
    base = tax_id.partition("-")[0]
    for candidate in (tax_id, base):
        if is_text_visible(candidate, joined_text):
            return candidate
    return None


def _is_document_number_visible(number: str, normalized_text: str) -> bool:
    """Tell whether a document number is printed, allowing a space or hyphen after the prefix."""
    parts = re.findall(r"[^\W\d_]+|\d+", normalize_text(number))
    pattern = r"[\s\-–.]*".join(map(re.escape, parts))
    return bool(parts) and re.search(rf"(?<![^\W_]){pattern}(?![^\W_])", normalized_text) is not None


def filter_visible_fields(extraction: dict, page_text: str) -> tuple[dict, list[str]]:
    """Return a copy with every value not found in the page text set to null, and the removed JSON Pointers."""
    filtered = copy.deepcopy(extraction)
    normalized_text = normalize_text(page_text)
    dates, text_without_dates = collect_visible_dates(normalized_text)
    numbers = collect_visible_numbers(text_without_dates)
    page_words = frozenset(normalized_text.split())
    removed: list[str] = []

    def filter_value(key: str, value: str) -> str | None:
        """Return the value when the page shows it."""
        if key == "tax_id":
            return _find_printed_tax_id(value, normalized_text)
        if key in _DATE_KEYS:
            return value if value in dates else None
        if key in _NUMBER_KEYS:
            return value if abs(Decimal(value)) in numbers else None
        if key == "number":
            return value if _is_document_number_visible(value, normalized_text) else None
        if key in _TEXT_KEYS:
            is_visible = is_text_visible(value, normalized_text) or (
                key in _WRAPPED_KEYS and is_wrapped_text_visible(value, page_words))
            return value if is_visible else None
        return value

    def filter_branch(node: object, pointer: str) -> None:
        """Filter the values of one branch in place, keeping every row."""
        if isinstance(node, list):
            for index, child in enumerate(node):
                filter_branch(child, f"{pointer}/{index}")
        elif isinstance(node, dict):
            for key, child in node.items():
                if isinstance(child, (dict, list)):
                    filter_branch(child, f"{pointer}/{key}")
                elif isinstance(child, str):
                    node[key] = filter_value(key, child)
                    if node[key] is None:
                        removed.append(f"{pointer}/{key}")

    for section in ("header", "issuer", "receiver", "lines", "header_taxes", "totals"):
        filter_branch(filtered[section], f"/{section}")
    return filtered, removed
