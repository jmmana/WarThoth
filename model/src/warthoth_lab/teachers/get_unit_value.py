"""Reading of one dotted field."""


def get_unit_value(document: dict, unit: str) -> object:
    """Return the value of a dotted field of a contract document."""
    value = document
    for name in unit.split("."):
        value = value[name]
    return value
