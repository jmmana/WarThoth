"""Explanation of why a case failed or was sent to review."""

from html import escape


def render_review_reasons(result: dict) -> str:
    """Render the failure, failed arithmetic, missing essentials and contract errors."""
    reasons = []
    failure = result["failure"]
    if failure is not None:
        words = {"missing prediction": "No hay respuesta del modelo para esta factura.",
                 "missing output": "La respuesta llegó vacía.",
                 "invalid JSON": "La respuesta no es un JSON válido."}
        reasons.append(escape(words.get(failure, f"El modelo reportó un error: {failure}")))
    for check in result["checks"]:
        if check["status"] == "failed":
            reasons.append(f"La suma no cuadra en <code>{escape(check['name'])}</code>: calculado "
                           f"{escape(check['expected'])}, leído {escape(check['observed'])}.")
        elif check["name"] == "/totals/grand_total" and check["status"] == "insufficient_data":
            reasons.append("No hay datos suficientes para comprobar el total a pagar.")
    reasons.extend(f"Falta un dato esencial: <code>{escape(pointer)}</code>."
                   for pointer in result["missing_essentials"])
    reasons.extend(f"No cumple el formato: {escape(str(error))}" for error in result["contract_errors"])
    if not reasons:
        return ""
    return f'<div class="reasons"><h4>Avisos automáticos (sin mirar la respuesta correcta)</h4><ul>{"".join(f"<li>{reason}</li>" for reason in reasons)}</ul></div>'
