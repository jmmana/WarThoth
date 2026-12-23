"""Fields of a view that the result cannot fill."""


def list_unfilled_fields(data: dict, sources: dict[str, str], field_states: dict) -> dict[str, str]:
    """Map every null or empty field of a view to why it is missing."""
    unfilled = {}

    def visit(value: object, path: str) -> None:
        """Walk the view and record the gaps."""
        if isinstance(value, dict):
            for name, item in value.items():
                visit(item, f"{path}/{name}")
        elif isinstance(value, list) and value:
            for number, item in enumerate(value):
                visit(item, f"{path}/{number}")
        elif value is None or value == []:
            source = sources.get(path, path)
            for prefix, origin in sources.items():
                if path.startswith(f"{prefix}/"):
                    source = origin if origin == "not_supported" else origin + path.removeprefix(prefix)
            unfilled[path] = field_states.get(source, "not_supported" if source == "not_supported" else "absent")

    visit(data, "")
    return unfilled
