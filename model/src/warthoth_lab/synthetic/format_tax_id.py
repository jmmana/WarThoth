"""Printed form of a company tax id."""


def format_tax_id(party: dict, is_dotted: bool) -> str:
    """Format a NIT with its check digit, or return the id of another country as it is."""
    if "tax_id" in party:
        return party["tax_id"]
    number = party["number"]
    if is_dotted:
        number = f"{int(number):,}".replace(",", ".")
    return f"{number}-{party['check_digit']}"
