"""Contract label that holds only the values the page prints."""


def build_label(facts: dict, printed: set[str]) -> dict:
    """Keep each fact whose pointer was printed and set every other field to null."""

    def select_printed(pointer: str, value):
        """Return the value only if its pointer was printed."""
        return value if pointer in printed else None

    def list_taxes(prefix: str, taxes: list[dict]) -> list[dict]:
        """List the taxes whose name appears on the page."""
        return [{"code": tax["code"],
                 "rate": select_printed(f"{prefix}/{index}/rate", tax["rate"]),
                 "taxable_base": select_printed(f"{prefix}/{index}/taxable_base", tax["taxable_base"]),
                 "amount": select_printed(f"{prefix}/{index}/amount", tax["amount"]),
                 "is_withholding": tax["is_withholding"]}
                for index, tax in enumerate(taxes) if f"{prefix}/{index}/code" in printed]

    def build_party(role: str) -> dict:
        """Build one party with its NIT exactly as printed."""
        party = facts[role]
        number = party["number"]
        if facts["has_dotted_tax_id"]:
            number = f"{int(number):,}".replace(",", ".")
        return {"name": select_printed(f"/{role}/name", party["name"]),
                "tax_id": select_printed(f"/{role}/tax_id", f"{number}-{party['check_digit']}")}

    lines = []
    for index, line in enumerate(facts["lines"]):
        prefix = f"/lines/{index}"
        entry = {field: select_printed(f"{prefix}/{field}", line[field])
                 for field in ("printed_line_number", "product_code", "description", "quantity", "unit",
                               "unit_price", "discount", "taxable_base", "line_total")}
        entry["taxes"] = list_taxes(f"{prefix}/taxes", line["taxes"])
        lines.append(entry)
    return {
        "schema_version": "0.1",
        "family": facts["family"],
        "header": {field: select_printed(f"/header/{field}", value) for field, value in facts["header"].items()},
        "issuer": build_party("issuer"),
        "receiver": build_party("receiver"),
        "lines": lines,
        "header_taxes": list_taxes("/header_taxes", facts["header_taxes"]),
        "totals": {field: select_printed(f"/totals/{field}", value) for field, value in facts["totals"].items()},
        "field_states": {},
    }
