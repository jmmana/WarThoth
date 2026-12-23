"""Colombian view oriented to DIAN names; it certifies nothing."""

import copy
import re

_WITHHOLDINGS = {"RET_FUENTE": "retencion_fuente", "RET_IVA": "retencion_iva", "RET_ICA": "retencion_ica"}
_TAXES = {"IVA": "iva", "INC": "inc", "ICA": "ica", "OTHER": "otros"}


def _split_tax_id(party: dict) -> dict:
    """Separate the check digit only when it is written after a hyphen."""
    found = re.fullmatch(r"([0-9][0-9.]*)-([0-9])", party["tax_id"] or "")
    nit, check_digit = (found[1], found[2]) if found else (party["tax_id"], None)
    return {"nombre": party["name"], "nit": nit, "digito_verificacion": check_digit}


def build_codian_view(result: dict) -> tuple[dict, dict[str, str]]:
    """Return the Colombian fields and where each one comes from."""
    document = copy.deepcopy(result["document"])
    header, totals = document["header"], document["totals"]
    is_invoice = document["family"] == "invoice"
    cufe = result["metadata"].get("cufe")
    grouped = {name: [] for name in (*_TAXES.values(), *_WITHHOLDINGS.values())}
    for tax in document["header_taxes"]:
        name = _WITHHOLDINGS.get(tax["code"]) or _TAXES.get(tax["code"], "otros")
        grouped[name].append({"tarifa": tax["rate"], "base": tax["taxable_base"], "valor": tax["amount"]})
    data = {
        "tipo_documento": document["family"],
        "numero": header["number"],
        "cufe" if is_invoice else "cude": cufe,
        "fecha_emision": header["issue_date"],
        "fecha_vencimiento": header["due_date"],
        "moneda": header["currency"],
        "emisor": _split_tax_id(document["issuer"]),
        "adquiriente": _split_tax_id(document["receiver"]),
        "autorizacion": {"numero": None, "prefijo": None, "desde": None, "hasta": None, "vigencia": None},
        "impuestos": {name: grouped[name] for name in _TAXES.values()},
        "retenciones": {name: grouped[name] for name in _WITHHOLDINGS.values()},
        "totales": {"subtotal": totals["subtotal"], "descuentos": totals["discount_total"],
                    "cargos": totals["charge_total"], "impuestos": totals["tax_total"],
                    "retenciones": totals["withholding_total"], "total_a_pagar": totals["grand_total"]},
    }
    sources = {"/numero": "/header/number", "/fecha_emision": "/header/issue_date",
               "/fecha_vencimiento": "/header/due_date", "/moneda": "/header/currency",
               "/emisor/nombre": "/issuer/name", "/emisor/nit": "/issuer/tax_id",
               "/adquiriente/nombre": "/receiver/name", "/adquiriente/nit": "/receiver/tax_id",
               "/autorizacion": "not_supported", "/totales/total_a_pagar": "/totals/grand_total",
               "/totales/subtotal": "/totals/subtotal", "/totales/descuentos": "/totals/discount_total",
               "/totales/cargos": "/totals/charge_total", "/totales/impuestos": "/totals/tax_total",
               "/totales/retenciones": "/totals/withholding_total"}
    return data, sources
