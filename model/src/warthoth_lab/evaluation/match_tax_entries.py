"""One to one, deterministic matching of tax entries within one scope."""

from .normalize_text import normalize_text
from .parse_decimal_value import parse_decimal_value


def _build_key(tax: dict, with_rate: bool) -> tuple:
    """Build the matching key of a tax from code, withholding flag and rate."""
    rate = parse_decimal_value(tax.get("rate")) if with_rate else None
    return (normalize_text(tax.get("code")), bool(tax.get("is_withholding")), rate)


def match_tax_entries(reference_taxes: list[dict], predicted_taxes: list[dict]) -> list[tuple[int | None, int | None]]:
    """Pair taxes by code and rate, then by code, then by remaining order."""
    pairs: list[tuple[int, int]] = []
    open_reference = list(range(len(reference_taxes)))
    open_predicted = list(range(len(predicted_taxes)))
    for with_rate in (True, False):
        for reference_index in list(open_reference):
            key = _build_key(reference_taxes[reference_index], with_rate)
            for predicted_index in open_predicted:
                if _build_key(predicted_taxes[predicted_index], with_rate) == key:
                    pairs.append((reference_index, predicted_index))
                    open_reference.remove(reference_index)
                    open_predicted.remove(predicted_index)
                    break
    pairs.extend(zip(open_reference, open_predicted))
    paired_count = min(len(open_reference), len(open_predicted))
    missing = [(index, None) for index in open_reference[paired_count:]]
    extra = [(None, index) for index in open_predicted[paired_count:]]
    return sorted(pairs) + missing + extra
