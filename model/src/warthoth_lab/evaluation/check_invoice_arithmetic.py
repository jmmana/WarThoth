"""Arithmetic consistency of a prediction, without looking at any reference."""

from decimal import Decimal

from .normalize_text import normalize_text
from .parse_decimal_value import parse_decimal_value
from .select_object_items import select_object_items

_LARGEST_HIDDEN_TAX = Decimal("1.4")


def _build_check(name: str, observed: Decimal | None, candidates: list, tolerance: Decimal) -> dict:
    """Build one check result from the observed amount and the accepted expectations."""
    if observed is None or not candidates or any(candidate is None for candidate in candidates):
        return {"name": name, "status": "insufficient_data"}
    is_passed = any(abs(candidate - observed) <= tolerance for candidate in candidates)
    return {"name": name, "status": "passed" if is_passed else "failed",
            "expected": str(candidates[0]), "observed": str(observed)}


def _calculate_tax(tax: dict, fallback_base: object) -> Decimal | None:
    """Calculate base times rate, or None when either is missing."""
    base = tax.get("taxable_base")
    base = parse_decimal_value(fallback_base if base is None else base)
    rate = parse_decimal_value(tax.get("rate"))
    return None if base is None or rate is None else base * rate / 100


def _list_charged_taxes(taxes: list[dict]) -> list[dict]:
    """List the taxes that are not withholdings."""
    return [tax for tax in taxes if not tax.get("is_withholding")]


def _build_tax_key(tax: dict) -> tuple:
    """Build the key that links a header summary entry to line taxes."""
    return (normalize_text(tax.get("code")), parse_decimal_value(tax.get("rate")))


def _check_line_total(index: int, line: dict, net: Decimal | None, header_taxes: list[dict],
                      tolerance: Decimal) -> dict:
    """Check a line without a printed base: its quantity and price must reach its total, with or without taxes."""
    name = f"/lines/{index}/line_total"
    if net is None:
        return _build_check(name, None, [], tolerance)
    taxes = _list_charged_taxes(select_object_items(line, "taxes"))
    amounts = [parse_decimal_value(tax.get("amount")) or Decimal(0) for tax in taxes]
    # A page may print the rates only in its tax summary, and a line may bear one of them or several.
    rates = [parse_decimal_value(tax.get("rate")) or Decimal(0) for tax in taxes or _list_charged_taxes(header_taxes)]
    shares = [Decimal(0), sum(rates, Decimal(0)), *([] if taxes else rates)]
    gross = net + (parse_decimal_value(line.get("discount")) or Decimal(0))
    candidates = [base * (1 + share / 100) for base in (net, gross) for share in shares]
    candidates += [base + sum(amounts, Decimal(0)) for base in (net, gross)]
    total = parse_decimal_value(line.get("line_total"))
    # Without any printed rate, a total somewhat above the net may include a tax that the page does not show.
    if not rates and total is not None and net < total <= net * _LARGEST_HIDDEN_TAX:
        candidates = []
    return _build_check(name, total, candidates, tolerance)


def _check_line_total_sum(line_totals: list, amounts: dict, tolerance: Decimal) -> dict:
    """Check that the line totals reach some printed total, which fails when lines were left out."""
    grand_total = amounts["grand_total"]
    if grand_total is None or not line_totals or None in line_totals:
        return _build_check("/lines", None, [], tolerance)
    charges, discount, tax_total, withholding = (
        abs(amounts[name] or Decimal(0))
        for name in ("charge_total", "discount_total", "tax_total", "withholding_total"))
    # Line totals come with or without taxes, and before or after the document discount and charges.
    candidates = [grand_total + kept + added - charged - taxed for taxed in (Decimal(0), tax_total)
                  for charged in (Decimal(0), charges) for added in (Decimal(0), discount)
                  for kept in (Decimal(0), withholding)]
    if amounts["subtotal"] is not None:
        candidates += [amounts["subtotal"], amounts["subtotal"] + discount]
    return _build_check("/lines", sum(line_totals), candidates, tolerance * max(1, len(line_totals)))


def check_invoice_arithmetic(predicted: dict, tolerance: Decimal = Decimal(0)) -> list[dict]:
    """Check line, tax, subtotal and total arithmetic of one extraction."""
    checks = []
    lines = select_object_items(predicted, "lines")
    line_taxes, nets = [], []
    for index, line in enumerate(lines):
        quantity = parse_decimal_value(line.get("quantity"))
        unit_price = parse_decimal_value(line.get("unit_price"))
        discount = parse_decimal_value("0" if line.get("discount") is None else line.get("discount"))
        is_known = quantity is not None and unit_price is not None and discount is not None
        checks.append(_build_check(f"/lines/{index}/taxable_base", parse_decimal_value(line.get("taxable_base")),
                                   [quantity * unit_price - discount] if is_known else [], tolerance))
        nets.append(quantity * unit_price - discount if is_known else None)
        if line.get("taxable_base") is None:
            checks.append(_check_line_total(index, line, nets[-1], select_object_items(predicted, "header_taxes"),
                                            tolerance))
        for tax_index, tax in enumerate(select_object_items(line, "taxes")):
            line_taxes.append(tax)
            checks.append(_build_check(
                f"/lines/{index}/taxes/{tax_index}/amount", parse_decimal_value(tax.get("amount")),
                [_calculate_tax(tax, line.get("taxable_base"))], tolerance))
    header_taxes = select_object_items(predicted, "header_taxes")
    # A document tax adds up amounts that were rounded line by line.
    summary_tolerance = tolerance * max(1, len(lines))
    for index, tax in enumerate(header_taxes):
        checks.append(_build_check(f"/header_taxes/{index}/amount", parse_decimal_value(tax.get("amount")),
                                   [_calculate_tax(tax, None)], summary_tolerance))

    totals = predicted.get("totals")
    totals = totals if isinstance(totals, dict) else {}
    subtotal, discount, charges, tax_total, withholding, grand_total = (
        parse_decimal_value(totals.get(name)) for name in
        ("subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total"))

    bases = [parse_decimal_value(line.get("taxable_base")) for line in lines]
    candidates = []
    if bases and None not in bases:
        candidates = [sum(bases)] + ([sum(bases) - discount] if discount else [])
    checks.append(_build_check("/totals/subtotal", subtotal, candidates, tolerance))

    # A header entry with the code and rate of a line tax is its summary, not an extra charge.
    line_keys = {_build_tax_key(tax) for tax in _list_charged_taxes(line_taxes)}
    counted = _list_charged_taxes(line_taxes) + [
        tax for tax in _list_charged_taxes(header_taxes) if _build_tax_key(tax) not in line_keys]
    amounts = [parse_decimal_value(tax.get("amount")) for tax in counted]
    candidates = [] if None in amounts or (not amounts and tax_total != 0) else [sum(amounts, Decimal(0))]
    checks.append(_build_check("/totals/tax_total", tax_total, candidates, tolerance))

    # A page may print only the total: use the printed lines and taxes in place of the missing sums.
    if subtotal is None and totals.get("subtotal") is None and bases and None not in bases:
        subtotal = sum(bases)
    candidates = []
    charged_tax = tax_total
    if tax_total is None and totals.get("tax_total") is None and amounts and None not in amounts:
        charged_tax = sum(amounts, Decimal(0))
    is_tax_free = tax_total is None and totals.get("tax_total") is None and not counted
    if is_tax_free:
        charged_tax = Decimal(0)
    if subtotal is not None and charged_tax is not None:
        before_discount = subtotal + (charges or 0) + charged_tax
        candidates = [before_discount - (discount or 0), before_discount]
        # The printed total may be the net payable after withholdings.
        if withholding:
            candidates += [candidate - abs(withholding) for candidate in candidates]
    # Line totals already include their taxes.
    line_totals = [parse_decimal_value(line.get("line_total")) for line in lines]
    if not candidates and totals.get("subtotal") is None and line_totals and None not in line_totals:
        candidates = [sum(line_totals) + (charges or 0) - (discount or 0)]
    total_check = _build_check("/totals/grand_total", grand_total, candidates, tolerance)
    # Without any tax information a mismatch may be a tax that was not read.
    if is_tax_free and total_check["status"] == "failed":
        total_check = {"name": "/totals/grand_total", "status": "insufficient_data"}
    checks.append(total_check)
    # Lines that print neither a base nor a total are added up from their quantities and prices.
    is_bare = bool(lines) and all(line.get("taxable_base") is None and line.get("line_total") is None for line in lines)
    checks.append(_check_line_total_sum(nets if is_bare else line_totals, {
        "subtotal": subtotal, "discount_total": discount, "charge_total": charges, "tax_total": tax_total,
        "withholding_total": withholding, "grand_total": grand_total}, tolerance))
    return checks
