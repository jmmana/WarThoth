"""The only way a labelled value reaches the page."""

from html import escape


def render_field(printed: set[str], pointer: str, text: str) -> str:
    """Mark a value as printed and return its HTML element."""
    printed.add(pointer)
    return f'<span data-field="{pointer}">{escape(text)}</span>'
