"""Local page that shows how a training is going."""

from html import escape

_PHASES = {"starting": "Preparando el entrenamiento", "training": "Entrenando",
           "reading": "Entrenamiento terminado: leyendo la validación"}


def _format_time(seconds: int | None) -> str:
    """Format a duration in hours and minutes."""
    return "sin calcular" if seconds is None else f"{seconds // 3600} h {seconds % 3600 // 60} min"


def _render_curve(points: list[tuple[int, float]], steps: int, title: str) -> str:
    """Draw one curve; the vertical axis stops at the 95th percentile so one hard document does not flatten it."""
    if len(points) < 2:
        return ""
    values = sorted(value for _, value in points)
    top = values[int(len(values) * 0.95) - 1] or 1
    path = " ".join(f"{40 + 650 * step / steps:.1f},{160 - 140 * min(value / top, 1):.1f}" for step, value in points)
    return (f'<h2>{escape(title)}</h2><svg viewBox="0 0 700 185" role="img" aria-label="{escape(title)}">'
            f'<path d="M40 20V160H690" fill="none" stroke="#c5cad3"/>'
            f'<polyline points="{path}" fill="none" stroke="#1f5fbf" stroke-width="2"/>'
            f'<text x="36" y="24" text-anchor="end">{top:.2f}</text><text x="36" y="163" text-anchor="end">0</text>'
            f'<text x="690" y="178" text-anchor="end">paso {steps}</text></svg>')


def render_progress_page(title: str, summary: dict, updated: str) -> str:
    """Render the page, which reloads itself every minute."""
    steps = summary["steps"]
    rows = [("Etapa", _PHASES[summary["phase"]]), ("Paso", f"{summary['step']} de {steps or '?'}")]
    if summary["phase"] == "training":
        rows += [("Tiempo restante de entrenamiento", _format_time(summary["seconds_left"])),
                 ("Error reciente al entrenar (menos es mejor)", f"{summary['recent_loss']:.4f}")]
    if summary["exams"]:
        rows.append(("Último examen (menos es mejor)", f"{summary['exams'][-1][1]:.4f}, "
                                                        f"en el paso {summary['exams'][-1][0]}"))
    if summary["read"]:
        rows.append(("Documentos leídos", f"{summary['read'][0]} de {summary['read'][1]}"))
    table = "".join(f"<tr><th>{escape(name)}</th><td>{escape(str(value))}</td></tr>" for name, value in rows)
    share = summary["share"] * 100
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><meta http-equiv="refresh" content="60">
<meta name="viewport" content="width=device-width"><title>{share:.0f} % · {escape(title)}</title><style>
body{{font:16px system-ui;max-width:760px;margin:32px auto;padding:0 16px;color:#1c2430}}h2{{font-size:17px;margin:28px 0 4px}}
progress{{width:100%;height:22px;accent-color:#1f5fbf}}table{{border-collapse:collapse;width:100%;margin-top:16px}}
th,td{{text-align:left;padding:8px 4px;border-bottom:1px solid #e3e6eb}}th{{font-weight:500;color:#4a5464}}
svg{{width:100%}}text{{font-size:11px;fill:#4a5464}}small{{color:#4a5464}}</style></head><body>
<h1>{escape(title)}: {share:.0f} %</h1><progress max="100" value="{share:.1f}">{share:.0f} %</progress>
<table>{table}</table>
{_render_curve(summary["losses"], steps or 1, "Error al entrenar")}
{_render_curve(summary["exams"], steps or 1, "Examen con documentos que no ha visto")}
<p><small>Última señal recibida: {escape(updated)}. Un error bajo al entrenar no prueba que lea bien facturas nuevas.</small></p>
</body></html>
"""
