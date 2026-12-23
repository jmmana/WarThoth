"""Essential parts without which a prediction can never be accepted automatically."""

from .select_object_items import select_object_items


def list_missing_essentials(predicted: dict) -> list[str]:
    """List the JSON Pointers of the essential parts that the prediction left empty."""
    header = predicted.get("header")
    header = header if isinstance(header, dict) else {}
    missing = [f"/header/{name}" for name in ("number", "issue_date", "currency")
               if not header.get(name)]
    issuer = predicted.get("issuer")
    # Without the issuer id nobody can tell whose invoice it is; one that prints none needs a person.
    if not isinstance(issuer, dict) or not issuer.get("tax_id"):
        missing.append("/issuer/tax_id")
    lines = select_object_items(predicted, "lines")
    # A unit price without its quantity means a column was read badly or not at all.
    missing += [f"/lines/{index}/quantity" for index, line in enumerate(lines)
                if line.get("unit_price") is not None and line.get("quantity") is None]
    return missing + ([] if lines else ["/lines"])
