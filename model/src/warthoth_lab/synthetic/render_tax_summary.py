"""HTML of the taxes and withholdings printed for the whole document."""

from .format_decimal import format_decimal
from .render_field import render_field


def render_tax_summary(printed: set[str], layout: dict, wording: dict, taxes: list[dict]) -> str:
    """Render the document level taxes the layout shows, recording printed values."""
    style = layout["summary"]
    selected = [(index, tax) for index, tax in enumerate(taxes)
                if style != "withholdings_only" or tax["is_withholding"]]
    if not selected:
        return ""
    rows = []
    for index, tax in selected:
        pointer = f"/header_taxes/{index}"
        name = render_field(printed, f"{pointer}/code", wording.get(tax["code"], tax["code"]))
        if tax["per_thousand"]:
            per_thousand = format_decimal(tax["per_thousand"], layout["number_style"])
            rate = f"{render_field(printed, f'{pointer}/rate', per_thousand)} x mil"
        else:
            rate = f"{render_field(printed, f'{pointer}/rate', format_decimal(tax['rate'], layout['number_style']))}%"
        amount = layout["symbol"] + render_field(printed, f"{pointer}/amount",
                                                format_decimal(tax["amount"], layout["number_style"]))
        base = ""
        if style in ("table", "rows_base"):
            base = layout["symbol"] + render_field(printed, f"{pointer}/taxable_base",
                                                  format_decimal(tax["taxable_base"], layout["number_style"]))
        if style == "table":
            rows.append(f"<tr><td>{name}</td><td>{rate}</td><td>{base}</td><td>{amount}</td></tr>")
        elif style == "rows_base":
            rows.append(f'<tr><td>{name} {rate} sobre {base}</td><td>{amount}</td></tr>')
        else:
            rows.append(f"<tr><td>{name} {rate}</td><td>{amount}</td></tr>")
    head = ""
    if style == "table":
        head = "<tr><th>Tipo</th><th>Tarifa</th><th>Base</th><th>Valor</th></tr>"
    return (f'<div class="taxes keep"><div class="caption">{wording["summary"]}</div>'
            f'<table class="{style}">{head}{"".join(rows)}</table></div>')
