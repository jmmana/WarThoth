"""HTML of the product lines in the columns a layout chooses."""

from .format_decimal import format_decimal
from .render_amount import render_amount
from .render_field import render_field

_FIELDS = {"base": "taxable_base"}
_NUMERIC = ("quantity", "unit_price", "discount", "base", "tax_amount", "line_total")


def _render_cell(printed: set[str], layout: dict, line: dict, index: int, column: str,
                 wording: dict) -> str:
    """Render one value of one line; an empty string means nothing is printed."""
    pointer = f"/lines/{index}"
    if column == "tax":
        tax = line["taxes"][0]
        rate = format_decimal(tax["rate"], layout["number_style"])
        if "base" in layout["columns"]:
            printed.add(f"{pointer}/taxes/0/taxable_base")
        return (f"{render_field(printed, f'{pointer}/taxes/0/code', wording.get(tax['code'], tax['code']))} "
                f"{render_field(printed, f'{pointer}/taxes/0/rate', rate)}%")
    if column == "tax_amount":
        return render_amount(printed, layout, f"{pointer}/taxes/0/amount", line["taxes"][0]["amount"])
    field = _FIELDS.get(column, column)
    value = line[field]
    if column == "discount" and layout["has_blank_zero_discount"] and not float(value):
        return ""
    if column in _NUMERIC and column != "quantity":
        return render_amount(printed, layout, f"{pointer}/{field}", value)
    if column == "quantity":
        value = format_decimal(value, layout["number_style"])
    return render_field(printed, f"{pointer}/{field}", value)


def render_line_table(printed: set[str], layout: dict, wording: dict, lines: list[dict]) -> str:
    """Render the product lines, recording every value that gets printed."""
    renamed = {"number": "printed_line_number", "code": "product_code"}
    layout = {**layout, "columns": tuple(renamed.get(column, column) for column in layout["columns"])}
    columns = layout["columns"]
    if layout["table"] in ("ticket", "cards"):
        head = ("printed_line_number", "product_code", "description")
        entries = []
        for index, line in enumerate(lines):
            top = " ".join(_render_cell(printed, layout, line, index, column, wording) for column in columns if column in head)
            values = "".join(
                f"<span><i>{wording[column]}</i> {_render_cell(printed, layout, line, index, column, wording)}</span>"
                for column in columns if column not in head)
            entries.append(f'<div class="entry keep"><div>{top}</div><div class="values">{values}</div></div>')
        return f'<div class="lines {layout["table"]}">{"".join(entries)}</div>'
    titles = "".join(f'<th class="col-{column}">{wording[column]}</th>' for column in columns)
    rows = "".join(
        '<tr class="keep">' + "".join(
            f'<td class="col-{column}">{_render_cell(printed, layout, line, index, column, wording)}</td>'
            for column in columns) + "</tr>"
        for index, line in enumerate(lines))
    return f'<table class="lines {layout["table"]}"><thead><tr>{titles}</tr></thead><tbody>{rows}</tbody></table>'
