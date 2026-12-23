"""Mark of a field, readable without colour."""


def render_field_mark(error: dict | None) -> str:
    """Render the ok, error or critical error mark."""
    if error is None:
        return '<span class="mark ok">✓ bien</span>'
    if error.get("is_critical"):
        return '<span class="mark bad">✗ error crítico</span>'
    return '<span class="mark bad">✗ error</span>'
