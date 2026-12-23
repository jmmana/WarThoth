"""Whether a data source annotates a field."""


def is_unit_known(unit: str, omitted: list[str] | tuple[str, ...]) -> bool:
    """Tell whether neither the field, nor a parent, nor a part of it is omitted."""
    return not any(unit == name or unit.startswith(f"{name}.") or name.startswith(f"{unit}.") for name in omitted)
