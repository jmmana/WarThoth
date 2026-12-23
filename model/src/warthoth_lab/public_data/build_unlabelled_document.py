"""Training document whose fields nobody has annotated yet."""

from ..inference.build_contract_document import build_contract_document
from ..teachers.list_scalar_units import list_scalar_units


def build_unlabelled_document(values: dict[str, str]) -> tuple[dict, list[str]]:
    """Return a contract reference with the few known values and the names of all the other fields."""
    document: dict = {"header": {}, "issuer": {}, "receiver": {}, "totals": {}}
    for unit, value in values.items():
        parent, _, name = unit.rpartition(".")
        document[parent][name] = value
    return (build_contract_document(document, has_contract_format=True),
            [*(unit for unit in list_scalar_units() if unit not in values), "lines"])
