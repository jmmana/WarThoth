"""HTML of a company that is neither the issuer nor the receiver."""

from html import escape

from .format_tax_id import format_tax_id


def render_third_party(third_party: tuple[str, dict] | None, wording: dict, is_dotted: bool) -> str:
    """Render its name and tax id as plain text, because no label may hold them."""
    if not third_party:
        return ""
    name, party = third_party
    return (f'<div class="keep" style="margin-bottom:12px"><b>{escape(name)}</b><br>'
            f'{wording["tax_id"]} {escape(format_tax_id(party, is_dotted))}</div>')
