"""Printed, zero, blank or no withholdings, with totals that still reconcile."""

import random
from decimal import Decimal

from .compute_rounded_amount import compute_rounded_amount
from .list_withholding_rules import list_withholding_rules

_WORDS = {
    "es": (("Total retenciones", "Retenciones", "Menos retenciones"), ("Neto a pagar", "Líquido a pagar", "A pagar")),
    "it": (("Totale ritenute",), ("Netto a pagare", "Netto da pagare")),
    "pt": (("Total retenções",), ("Líquido a pagar", "Valor a receber")),
}
_BLANKS = ("", "______", "-", "—", "...........")


def vary_withholdings(facts: dict, layout: dict, country: str, seed: str) -> tuple[dict, dict, dict]:
    """Return facts, layout and what was done; blank rows are printed text that no label holds."""
    generator = random.Random(f"{seed}:withholdings")
    rules = list_withholding_rules().get(country)
    taxes = [tax for tax in facts["header_taxes"] if not tax["is_withholding"]]
    facts = {**facts, "header_taxes": taxes, "net_payable": facts["totals"]["grand_total"],
             "totals": {**facts["totals"], "withholding_total": None}}
    mode = "none"
    if rules:
        mode = generator.choices(("printed", "zero", "blank", "none"), weights=(52, 18, 15, 15))[0]
    if mode == "none":
        return facts, layout, {"mode": mode}

    places = layout["decimals"] if facts["header"]["currency"] != "USD" else 2
    subtotal = Decimal(facts["totals"]["subtotal"])
    tax_total = Decimal(facts["totals"]["tax_total"])
    count = generator.choices((1, 2, 3), weights=(50, 35, 15))[0]
    chosen = generator.sample(rules, min(count, len(rules)))
    names = [generator.choice(rule[3]) if rule[3] else None for rule in chosen]
    words = layout.get("words")
    if words:
        totals_names, net_names = _WORDS[layout["language"]]
        words = {**words, "withholding_total": generator.choice(totals_names), "net": generator.choice(net_names)}
        layout = {**layout, "words": words}

    fields = layout["totals"]
    if "withholding_total" not in fields and (mode == "zero" or generator.random() < 0.6):
        position = fields.index("grand_total")
        layout = {**layout, "totals": fields[:position] + ("withholding_total",) + fields[position:]}
    if mode == "blank":
        return facts, layout, {"mode": mode, "rows": [(rule[0], name) for rule, name in zip(chosen, names)],
                               "blank": generator.choice(_BLANKS), "has_total": generator.random() < 0.5}

    zero = compute_rounded_amount(Decimal(0), places)
    rows = []
    for (code, rates, base_kind, _), name in zip(chosen, names):
        rate = generator.choice(rates)
        base = tax_total if base_kind == "tax" else subtotal
        per_thousand = None
        if code == "RET_ICA":
            per_thousand, rate = rate, format((Decimal(rate) / 10).normalize(), "f")
        amount = compute_rounded_amount(base * Decimal(rate) / 100, places)
        if mode == "zero":
            rate, amount, per_thousand, base = "0", zero, None, zero
        elif not amount:
            continue
        rows.append({"code": code, "rate": rate, "taxable_base": str(base), "amount": str(amount),
                     "is_withholding": True, "per_thousand": per_thousand, "name": name})
    withheld = sum((Decimal(row["amount"]) for row in rows), zero)
    # A zero is sometimes only a total, without a row of its own.
    if mode == "zero" and generator.random() < 0.4:
        rows = []
    facts["header_taxes"] = taxes + rows
    facts["totals"]["withholding_total"] = str(withheld) if rows or mode == "zero" else None
    facts["net_payable"] = str(Decimal(facts["totals"]["grand_total"]) - withheld)
    if mode == "printed" and words and generator.random() < 0.65:
        layout = {**layout, "has_net_payable": True}
    return facts, layout, {"mode": mode}
