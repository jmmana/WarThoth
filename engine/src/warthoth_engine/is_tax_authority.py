"""Tax offices that print themselves on invoices they did not issue."""

import re
import unicodedata

# Full names only: acronyms such as SAT or SII are also part of ordinary company names.
_AUTHORITY_NAMES = re.compile(
    r"\bdian\b|impuestos y aduanas nacionales|servicio de administracion tributaria|servicio de impuestos internos|"
    r"servicio de rentas internas|superintendencia nacional de aduanas|agencia estatal de administracion tributaria")
# Public id of the Colombian tax office, for answers that take only its number.
_AUTHORITY_IDS = ("800197268",)


def is_tax_authority(party: dict) -> bool:
    """Tell whether a party looks like a tax office, by its name or its public id."""
    plain = unicodedata.normalize("NFKD", party.get("name") or "")
    name = " ".join("".join(char for char in plain if not unicodedata.combining(char)).casefold().split())
    digits = re.sub(r"\D", "", party.get("tax_id") or "")
    # The id may carry its check digit.
    is_known_id = any(digits.startswith(known) and len(digits) <= len(known) + 1 for known in _AUTHORITY_IDS)
    return is_known_id or bool(_AUTHORITY_NAMES.search(name))
