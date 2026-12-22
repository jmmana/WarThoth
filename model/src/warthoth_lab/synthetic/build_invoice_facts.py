"""Fictional facts of one invoice or note, with arithmetic that adds up."""

import datetime
import random
from decimal import Decimal

from .compute_rounded_amount import compute_rounded_amount

_PRODUCTS = ("Resma de papel carta", "Tornillo galvanizado de media pulgada", "Café molido bolsa de una libra",
             "Cable eléctrico calibre doce", "Guantes de nitrilo talla mediana", "Aceite hidráulico en caneca",
             "Silla ergonómica con apoyabrazos", "Servicio de mantenimiento preventivo", "Arroz blanco en bulto",
             "Pintura vinilo color blanco", "Licencia de software administrativo", "Transporte urbano de carga",
             "Detergente líquido industrial", "Cemento gris de uso general", "Asesoría contable mensual",
             "Bombillo LED de luz fría", "Tubería sanitaria de cuatro pulgadas", "Harina de trigo fortificada")
_DETAILS = ("referencia especial para bodega principal", "incluye instalación y pruebas en sitio",
            "presentación por caja según pedido del cliente", "entrega parcial correspondiente al periodo actual",
            "con garantía de fábrica y soporte técnico")
_UNITS = ("UND", "CAJA", "KG", "HORA", "MT", "GL", "PAQ")
_WITHHOLDING_RATES = ("2.5", "3.5", "4", "11")
_ICA_PER_THOUSAND = ("4.14", "6.9", "9.66", "11.04", "13.8")


def _count_lines(generator: random.Random) -> int:
    """Pick a line count: mostly several lines, sometimes enough for two pages."""
    draw = generator.random()
    if draw < 0.15:
        return 1
    if draw < 0.74:
        return generator.randint(2, 12)
    return generator.randint(26, 40)


def _build_line(generator: random.Random, position: int, profile: str, places: int, is_dollar: bool,
                can_discount: bool) -> dict:
    """Build one line with its tax."""
    unit = generator.choice(_UNITS)
    quantity = Decimal(generator.randint(1, 40))
    if unit in ("KG", "HORA", "MT") and generator.random() < 0.4:
        quantity += Decimal("0.5")
    if is_dollar:
        unit_price = Decimal(generator.randint(100, 90000)) / 100
    else:
        unit_price = Decimal(generator.randint(8, 4000) * 100 + generator.choice((0, 0, 50, 90)))
    unit_price = compute_rounded_amount(unit_price, places)
    gross = compute_rounded_amount(quantity * unit_price, places)
    percent = generator.choice((5, 10, 15)) if can_discount and generator.random() < 0.3 else 0
    discount = compute_rounded_amount(gross * percent / 100, places)
    base = gross - discount
    code, rate = "IVA", "19"
    if profile == "mixed":
        rate = generator.choice(("19", "19", "5", "0"))
    elif profile == "consumption":
        code, rate = generator.choice((("INC", "8"), ("INC", "8"), ("IVA", "19")))
    amount = compute_rounded_amount(base * Decimal(rate) / 100, places)
    description = generator.choice(_PRODUCTS)
    if generator.random() < 0.25:
        description += f", {generator.choice(_DETAILS)}"
    return {
        "printed_line_number": str(position + 1),
        "product_code": f"{generator.choice('ABCDEFPRST')}{generator.choice('KMNXZ')}-{generator.randint(100, 9999)}",
        "description": description,
        "quantity": str(quantity),
        "unit": unit,
        "unit_price": str(unit_price),
        "discount": str(discount),
        "taxable_base": str(base),
        "taxes": [{"code": code, "rate": rate, "taxable_base": str(base), "amount": str(amount),
                   "is_withholding": False}],
        "line_total": str(base + amount),
    }


def _build_withholdings(generator: random.Random, subtotal: Decimal, vat: Decimal, places: int) -> list[dict]:
    """Build the withholdings printed at document level."""
    taxes = []
    if generator.random() < 0.7:
        rate = generator.choice(_WITHHOLDING_RATES)
        taxes.append(("RET_FUENTE", rate, subtotal, compute_rounded_amount(subtotal * Decimal(rate) / 100, places), None))
    if generator.random() < 0.6:
        per_thousand = generator.choice(_ICA_PER_THOUSAND)
        rate = format((Decimal(per_thousand) / 10).normalize(), "f")
        amount = compute_rounded_amount(subtotal * Decimal(per_thousand) / 1000, places)
        taxes.append(("RET_ICA", rate, subtotal, amount, per_thousand))
    if vat and generator.random() < 0.5:
        taxes.append(("RET_IVA", "15", vat, compute_rounded_amount(vat * 15 / 100, places), None))
    return [{"code": code, "rate": rate, "taxable_base": str(base), "amount": str(amount),
             "is_withholding": True, "per_thousand": per_thousand}
            for code, rate, base, amount, per_thousand in taxes]


def build_invoice_facts(seed: str, layout: dict, issuer: dict, receiver: dict) -> dict:
    """Build the facts of one document from a seed, limited to what the layout can show."""
    generator = random.Random(f"{seed}:facts")
    family = generator.choices(("invoice", "credit_note", "debit_note"), weights=(70, 18, 12))[0]
    is_dollar = generator.random() < 0.12 and layout["has_currency"]
    places = 2 if is_dollar else layout["decimals"]
    profile = generator.choices(("standard", "mixed", "consumption"), weights=(35, 50, 15))[0]
    can_discount = "discount" in layout["columns"]
    lines = [_build_line(generator, position, profile, places, is_dollar, can_discount)
             for position in range(min(_count_lines(generator), layout["line_limit"]))]

    subtotal = sum(Decimal(line["taxable_base"]) for line in lines)
    discount = sum(Decimal(line["discount"]) for line in lines)
    grouped: dict[tuple[str, str], list[Decimal]] = {}
    for line in lines:
        tax = line["taxes"][0]
        sums = grouped.setdefault((tax["code"], tax["rate"]), [Decimal(0), Decimal(0)])
        sums[0] += Decimal(tax["taxable_base"])
        sums[1] += Decimal(tax["amount"])
    header_taxes = [{"code": code, "rate": rate, "taxable_base": str(base), "amount": str(amount),
                     "is_withholding": False, "per_thousand": None}
                    for (code, rate), (base, amount) in sorted(grouped.items())]
    tax_total = sum(amount for _, amount in grouped.values())
    vat = sum(amount for (code, _), (_, amount) in grouped.items() if code == "IVA")
    withholdings = []
    if not is_dollar and generator.random() < 0.5:
        withholdings = _build_withholdings(generator, subtotal, vat, places)
    withheld = sum(Decimal(tax["amount"]) for tax in withholdings)
    charge = None
    if "charge_total" in layout["totals"] and generator.random() < 0.2:
        charge = compute_rounded_amount(Decimal(generator.randint(5, 90)) * (1 if is_dollar else 1000), places)
    grand_total = subtotal + tax_total + (charge or 0)

    issue_date = datetime.date(2025, 1, 1) + datetime.timedelta(days=generator.randrange(720))
    due_date = issue_date + datetime.timedelta(days=generator.choice((0, 15, 30, 45, 60)))
    prefix = {"invoice": "FE", "credit_note": "NC", "debit_note": "ND"}[family]
    return {
        "family": family,
        "header": {
            "number": f"{prefix}{generator.choice(('', '-', 'A', 'B'))}{generator.randint(100, 99999)}",
            "issue_date": issue_date.isoformat(),
            "due_date": due_date.isoformat(),
            "currency": "USD" if is_dollar else "COP",
            "purchase_order_reference": f"OC-{generator.randint(1000, 999999)}" if generator.random() < 0.55 else None,
        },
        "issuer": issuer,
        "receiver": receiver,
        "lines": lines,
        "header_taxes": header_taxes + withholdings,
        "totals": {
            "subtotal": str(subtotal),
            "discount_total": str(discount) if discount else None,
            "charge_total": str(charge) if charge else None,
            "tax_total": str(tax_total),
            "withholding_total": str(withheld) if withholdings else None,
            "grand_total": str(grand_total),
        },
        "net_payable": str(grand_total - withheld),
        "has_dotted_tax_id": generator.random() < 0.6,
    }
