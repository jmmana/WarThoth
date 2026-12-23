"""HTML of one value and of its ok or error mark."""

from html import escape


def render_field_value(value: object, empty_text: str = "vacío") -> str:
    """Render an escaped value, naming empty ones."""
    if value is None or value == "":
        return f'<span class="empty">{empty_text}</span>'
    if isinstance(value, bool):
        return "sí" if value else "no"
    return escape(str(value))
