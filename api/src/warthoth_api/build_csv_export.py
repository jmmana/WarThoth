"""CSV of the approved documents, safe to open in a spreadsheet."""

import csv
import io
import re

_COLUMNS = {
    "header": ("number", "issue_date", "due_date", "currency", "purchase_order_reference"),
    "issuer": ("name", "tax_id"), "receiver": ("name", "tax_id"),
    "totals": ("subtotal", "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total"),
}
_NEGATIVE_NUMBER = re.compile(r"-\d+(\.\d+)?")
_FORMULA_STARTS = ("=", "+", "-", "@", "\t", "\r", "\n")


def _protect_cell(value: object) -> str:
    """Prefix a quote to text a spreadsheet would run; plain negative numbers stay numbers."""
    text = "" if value is None else str(value)
    if text.startswith(_FORMULA_STARTS) and not _NEGATIVE_NUMBER.fullmatch(text):
        return "'" + text
    return text


def build_csv_export(approved: list[dict]) -> bytes:
    """Build one row per approved document, UTF-8 with BOM."""
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    names = [name if section in ("header", "totals") else f"{section}_{name}"
             for section, fields in _COLUMNS.items() for name in fields]
    writer.writerow(["id", "file_name", "family", *names, "revision", "approved_at", "approval_reason"])
    for item in approved:
        document = item["document"]
        values = [document[section].get(name) for section, fields in _COLUMNS.items() for name in fields]
        writer.writerow([_protect_cell(value) for value in (
            item["id"], item["file_name"], document["family"], *values, item["revision"], item["approved_at"],
            item["approval_reason"])])
    return buffer.getvalue().encode("utf-8-sig")
