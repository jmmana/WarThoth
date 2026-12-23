"""Translation of a field path to the names of the standard invoice."""

from .field_names import LINE, TOTALS


def map_standard_path(path: str) -> str:
    """Return the standard JSON Pointer of an internal one; other text is returned unchanged."""
    parts = path.split("/")
    if len(parts) < 2 or parts[0]:
        return path
    if parts[1] == "header":
        del parts[1]
    elif parts[1] == "family":
        parts[1] = "document_type"
    elif parts[1] == "header_taxes":
        parts[1] = "taxes"
    elif parts[1] == "totals" and len(parts) > 2:
        parts[2] = TOTALS.get(parts[2], parts[2])
    elif parts[1] == "lines" and len(parts) > 3:
        parts[3] = LINE.get(parts[3], parts[3])
    if parts[1:2] in (["lines"], ["taxes"]) and parts[-1] in ("code", "is_withholding"):
        parts[-1] = "type"
    return "/".join(parts)
