"""Detection of values the model gave that the contract document could not keep."""

_SECTIONS = ("header", "issuer", "receiver", "totals")


def _list_emptied_fields(answer: object, document: dict, path: str) -> list[str]:
    """List the fields that had a value in the answer and are empty in the document."""
    if not isinstance(answer, dict):
        return []
    return [f"{path}/{name}" for name, value in document.items()
            if value is None and answer.get(name) not in (None, "")]


def list_lost_values(answer: dict, document: dict) -> list[str]:
    """List the JSON Pointers of answer values that normalization left empty or replaced."""
    lost = [] if answer.get("family") in (None, "", document["family"]) else ["/family"]
    for section in _SECTIONS:
        lost += _list_emptied_fields(answer.get(section), document[section], f"/{section}")
    lines = answer.get("lines")
    lines = lines if isinstance(lines, list) else []
    # Rows can only be paired when normalization dropped none of them.
    if len(lines) != len(document["lines"]):
        return lost + (["/lines"] if lines else [])
    for index, (raw_line, line) in enumerate(zip(lines, document["lines"])):
        lost += _list_emptied_fields(raw_line, line, f"/lines/{index}")
    return lost
