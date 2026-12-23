"""One to one, deterministic matching of invoice rows."""

from collections import Counter

from .normalize_text import normalize_text


def _build_key(row: dict, field_name: str) -> str | None:
    """Build the normalized matching key of a row, if it has one."""
    value = row.get(field_name)
    return None if value is None else normalize_text(value) or None


def match_line_rows(reference_rows: list[dict], predicted_rows: list[dict]) -> list[tuple[int | None, int | None]]:
    """Pair rows by line number, code, description and then remaining order."""
    pairs: list[tuple[int, int]] = []
    open_reference = list(range(len(reference_rows)))
    open_predicted = list(range(len(predicted_rows)))
    for field_name in ("printed_line_number", "product_code", "description"):
        reference_counts = Counter(_build_key(row, field_name) for row in reference_rows)
        predicted_counts = Counter(_build_key(row, field_name) for row in predicted_rows)
        for reference_index in list(open_reference):
            key = _build_key(reference_rows[reference_index], field_name)
            if key is None:
                continue
            if field_name == "printed_line_number" and (reference_counts[key] != 1 or predicted_counts[key] != 1):
                continue
            for predicted_index in open_predicted:
                if _build_key(predicted_rows[predicted_index], field_name) == key:
                    pairs.append((reference_index, predicted_index))
                    open_reference.remove(reference_index)
                    open_predicted.remove(predicted_index)
                    break
    pairs.extend(zip(open_reference, open_predicted))
    paired_count = min(len(open_reference), len(open_predicted))
    missing = [(index, None) for index in open_reference[paired_count:]]
    extra = [(None, index) for index in open_predicted[paired_count:]]
    return sorted(pairs) + missing + extra
