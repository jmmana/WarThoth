"""Compact cell of one value inside the line and tax tables."""

from .render_field_value import render_field_value


def render_comparison_cell(expected: object, observed: object, is_wrong: bool, is_critical: bool,
                           kind: str = "value") -> str:
    """Render the value read with its mark, adding the expected value when wrong."""
    if not is_wrong:
        if expected is None and observed is None:
            return '<td class="blank">—</td>'
        return f'<td class="{kind}"><span class="mark ok">✓</span> {render_field_value(observed)}</td>'
    word = "crítico" if is_critical else "error"
    return (f'<td class="{kind} wrong"><span class="mark bad">✗ {word}</span> {render_field_value(observed, "no leído")}'
            f'<small>esperado: {render_field_value(expected)}</small></td>')
