"""HTML of the fields that only one country prints."""

from .render_field import render_field

_CAPTIONS = {"cufe": "CUFE:", "cude": "CUDE:", "dian_resolution": "Resolución DIAN No."}


def render_country_values(printed: set[str], values: dict) -> str:
    """Render each own field that has a value."""
    rows = "".join(f"<div>{_CAPTIONS[field]} {render_field(printed, f'/country_values/{field}', value)}</div>"
                   for field, value in values.items() if value)
    return f'<div class="keep" style="overflow-wrap:anywhere;margin-bottom:14px">{rows}</div>' if rows else ""
