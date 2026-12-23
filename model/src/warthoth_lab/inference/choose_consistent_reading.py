"""Choice between several readings of one invoice by their own arithmetic."""

from decimal import Decimal

from ..evaluation.check_invoice_arithmetic import check_invoice_arithmetic
from ..evaluation.list_missing_essentials import list_missing_essentials
from .build_contract_document import build_contract_document
from .rename_standard_answer import rename_standard_answer


def _measure_doubt(answer: dict, tolerance: Decimal) -> tuple:
    """Order a reading: first what its totals contradict, then its share of bad lines, then what it lacks."""
    document = build_contract_document(rename_standard_answer(answer), has_contract_format=True)
    checks = check_invoice_arithmetic(document, tolerance)
    is_line = [check["name"].startswith("/lines/") for check in checks]
    failed = [check["status"] == "failed" for check in checks]
    unproven = [check["status"] == "insufficient_data" for check in checks]
    general = sum(bad and not line for bad, line in zip(failed, is_line))
    in_lines = sum(bad and line for bad, line in zip(failed, is_line)) / max(1, len(document["lines"]))
    missing = list_missing_essentials(document)
    return (general + (not document["lines"]), in_lines, len(missing),
            sum(gap and not line for gap, line in zip(unproven, is_line)))


def choose_consistent_reading(whole: dict | None, joined: dict, tolerance: Decimal = Decimal(1)) -> dict:
    """Return the most consistent of the whole reading, the joined pages, and the pages with the whole's lines."""
    candidates = [joined]
    if whole is not None:
        candidates = [whole, {**joined, "lines": whole.get("lines")}, joined]
    # The first one wins a tie.
    return min(candidates, key=lambda answer: _measure_doubt(answer, tolerance))
