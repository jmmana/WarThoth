"""The only way an amount of money reaches the page."""

from .format_decimal import format_decimal
from .render_field import render_field


def render_amount(printed: set[str], layout: dict, pointer: str, value: str) -> str:
    """Render an amount with the currency symbol where the layout puts it."""
    text = render_field(printed, pointer, format_decimal(value, layout["number_style"]))
    return f"{layout['symbol']}{text}{layout.get('symbol_after', '')}"
