"""Conversion of one IDSEM electricity bill to the invoice contract."""

import re
from decimal import Decimal

from ..inference.build_contract_document import build_contract_document
from .build_certain_date import build_certain_date

# Lines have no description in the labels; the other totals are not printed as one value on every template.
_OMITTED = ["family", "header.due_date", "header.purchase_order_reference", "lines", "totals.subtotal",
            "totals.discount_total", "totals.charge_total", "totals.tax_total", "totals.withholding_total"]
_MAXIMUM_PAGES = 3


def _read_amount(text: object) -> Decimal | None:
    """Return an amount written with a decimal comma."""
    digits = str(text).replace(".", "")
    return Decimal(digits.replace(",", ".")) if re.fullmatch(r"-?\d+(,\d+)?", digits) else None


def _build_pattern(value: str) -> str:
    """Build a search that does not match a part of a longer number."""
    return rf"(?<![\d.,]){re.escape(value)}(?![.,]?\d)"


def _read_date(label: dict, pages: list[str]) -> tuple[str, str] | None:
    """Return the issue date and how it is printed; a numeric print must not be ambiguous."""
    words = str(label.get("F3", ""))
    iso = re.fullmatch(r"(\d{2})\.(\d{2})\.(\d{4})", str(label.get("F3p", "")))
    if not iso:
        return None
    day, month, year = map(int, iso.groups())
    if any(words in page for page in pages):
        return f"{year:04d}-{month:02d}-{day:02d}", words
    for printed in (label.get("F3s"), label.get("F3p")):
        if printed and any(printed in page for page in pages):
            date = build_certain_date(day, month, year)
            return (date, printed) if date else None
    return None


def _check_arithmetic(amounts: dict[str, Decimal]) -> bool:
    """Check the sums and the three taxes of a bill, allowing one cent of rounding."""
    cent = Decimal("0.01")
    pairs = [(amounts["J1"] + amounts["J2"], amounts["J3"]),
             (amounts["J3"] + amounts["N2"] + amounts["M4"], amounts["J4"]),
             (amounts["N7"] + amounts["M4"], amounts["J4"]),
             (amounts["J4"] + amounts["N8"] + amounts["N5"], amounts["J5"]),
             (amounts["J3"] * amounts["N1"] / 100, amounts["N2"]),
             (amounts["N7"] * amounts["N6"] / 100, amounts["N8"]),
             (amounts["M4"] * amounts["N4"] / 100, amounts["N5"])]
    return all(abs(first - second) <= cent for first, second in pairs)


def convert_idsem_label(label: dict, page_texts: list[str]) -> tuple[dict, list[str], list[int]] | None:
    """Return the reference, its omitted fields and the pages that print it, or None when a value is doubtful."""
    pages = [" ".join(text.split()) for text in page_texts]
    names = ("J1", "J2", "J3", "J4", "J5", "M4", "N1", "N2", "N4", "N5", "N6", "N7", "N8")
    amounts = {name: _read_amount(label.get(name)) for name in names}
    texts = {name: " ".join(str(label.get(name, "")).split()) for name in ("B1", "B2", "C1", "C2", "F1")}
    date = _read_date(label, pages)
    if None in amounts.values() or not all(texts.values()) or date is None or not _check_arithmetic(amounts):
        return None
    searches = [re.escape(value) for value in (*texts.values(), date[1])]
    searches += [_build_pattern(label[name]) for name in ("J3", "J5", "M4", "N1", "N2", "N5", "N7", "N8")]
    searches += [rf"(?<![\d.,]){re.escape(label[name])}\s?%" for name in ("N4", "N6")] + ["€"]
    chosen = [0]
    for search in searches:
        found = [number for number, page in enumerate(pages) if re.search(search, page)]
        if not found:
            return None
        if not set(found) & set(chosen):
            chosen.append(found[0])
    if len(chosen) > _MAXIMUM_PAGES:
        return None
    taxes = [{"code": code, "rate": label[rate], "taxable_base": label[base], "amount": label[amount]}
             for code, rate, base, amount in (("OTHER", "N1", "J3", "N2"), ("IVA", "N6", "N7", "N8"),
                                              ("IVA", "N4", "M4", "N5"))]
    reference = build_contract_document({
        "header": {"number": texts["F1"], "issue_date": date[0], "currency": "EUR"},
        "issuer": {"name": texts["C1"], "tax_id": texts["C2"]},
        "receiver": {"name": texts["B1"], "tax_id": texts["B2"]},
        "header_taxes": taxes, "totals": {"grand_total": label["J5"]}})
    # The page calls the tax IVA on some templates and IGIC on others, so its name is not asked for.
    return reference, [*_OMITTED, "header_taxes.name"], sorted(number + 1 for number in chosen)
