"""Removal of the fields a data source does not annotate."""


def remove_omitted_fields(document: dict, omitted: list[str] | tuple[str, ...]) -> dict:
    """Return a copy without the dotted paths, applying each one to every item of a list."""

    def copy_value(value: object, prefix: str) -> object:
        """Copy one value below its dotted prefix."""
        if isinstance(value, list):
            return [copy_value(item, prefix) for item in value]
        if not isinstance(value, dict):
            return value
        return {name: copy_value(item, f"{prefix}{name}.") for name, item in value.items()
                if f"{prefix}{name}" not in omitted}

    return copy_value(document, "")
