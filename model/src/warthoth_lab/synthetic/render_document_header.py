"""HTML of the issuer heading, document data and parties."""

from html import escape

from .format_date import format_date
from .render_field import render_field


def _format_tax_id(party: dict, is_dotted: bool) -> str:
    """Format a NIT with its check digit."""
    number = party["number"]
    if is_dotted:
        number = f"{int(number):,}".replace(",", ".")
    return f"{number}-{party['check_digit']}"


def _render_party(printed: set[str], wording: dict, facts: dict, role: str) -> str:
    """Render the name, NIT and contact data of one party."""
    party = facts[role]
    name = render_field(printed, f"/{role}/name", party["name"])
    tax_id = render_field(printed, f"/{role}/tax_id", _format_tax_id(party, facts["has_dotted_tax_id"]))
    return (f'<div class="party {role}"><div class="caption">{wording[role]}</div><div class="name">{name}</div>'
            f'<div>{wording["tax_id"]} {tax_id}</div><div>{escape(party["address"])}, {escape(party["city"])}</div>'
            f'<div>Tel. {party["phone"]}</div><div>{escape(party["email"])}</div></div>')


def render_document_header(printed: set[str], layout: dict, wording: dict, facts: dict) -> dict[str, str]:
    """Render the heading and the parties section of a layout."""
    header = facts["header"]
    title = render_field(printed, "/family", wording[facts["family"]])
    number = render_field(printed, "/header/number", header["number"])
    data = [(wording["issue_date"],
             render_field(printed, "/header/issue_date", format_date(header["issue_date"], layout["date_style"])))]
    if layout["has_due_date"]:
        data.append((wording["due_date"], render_field(
            printed, "/header/due_date", format_date(header["due_date"], layout["date_style"]))))
    if layout["has_purchase_order"] and header["purchase_order_reference"]:
        data.append((wording["purchase_order_reference"], render_field(
            printed, "/header/purchase_order_reference", header["purchase_order_reference"])))
    if layout["has_currency"]:
        data.append((wording["currency"], render_field(printed, "/header/currency", header["currency"])))
    rows = "".join(f"<div><span>{label}:</span> {value}</div>" for label, value in data)
    document = (f'<div class="document"><div class="title">{title}</div>'
                f'<div class="number">{wording["number"]} {number}</div><div class="data">{rows}</div></div>')
    issuer = _render_party(printed, wording, facts, "issuer")
    receiver = _render_party(printed, wording, facts, "receiver")
    if layout["parties"] == "receiver_first":
        parties = [receiver, issuer]
        heading = f'<div class="heading {layout["header"]} keep">{document}</div>'
    else:
        parties = [receiver]
        heading = f'<div class="heading {layout["header"]} keep">{issuer}{document}</div>'
    return {
        "header": heading,
        "parties": f'<div class="parties {layout["parties"]} keep">{"".join(parties)}</div>',
    }
