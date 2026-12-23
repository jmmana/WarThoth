"""Registry of the fields that only one country uses."""

# Adding a country means adding its entry here, with real examples to test it.
_FIELDS = {
    "CO": {"invoice": ("cufe", "dian_resolution"), "credit_note": ("cude",), "debit_note": ("cude",)},
}


def list_country_fields(country: str | None, document_type: str = "invoice") -> tuple[str, ...]:
    """List the own fields of a country for one document type; none for an unregistered country."""
    return _FIELDS.get(country, {}).get(document_type, ())
