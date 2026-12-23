"""Canonical view: the whole document as extracted."""

import copy


def build_canonical_view(result: dict) -> tuple[dict, dict[str, str]]:
    """Return the document and where each field comes from."""
    document = copy.deepcopy(result["document"])
    document.pop("field_states", None)
    return document, {}
