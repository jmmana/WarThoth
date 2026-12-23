"""HTML of the document totals."""

from .format_decimal import format_decimal
from .render_amount import render_amount


def render_totals_block(printed: set[str], layout: dict, wording: dict, facts: dict) -> str:
    """Render the totals the layout shows, recording printed values."""
    rows = []
    for field in layout["totals"]:
        value = facts["totals"][field]
        if value is None:
            continue
        text = render_amount(printed, layout, f"/totals/{field}", value)
        rows.append(f'<div class="total {field}"><span>{wording[field]}</span><b>{text}</b></div>')
    if layout["has_net_payable"] and facts["totals"]["withholding_total"]:
        net = format_decimal(facts["net_payable"], layout["number_style"])
        rows.append(f'<div class="total net"><span>{wording["net"]}</span><b>{layout["symbol"]}{net}</b></div>')
    return f'<div class="totals {layout["totals_style"]} keep">{"".join(rows)}</div>'
