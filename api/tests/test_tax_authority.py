"""A correction that keeps the tax office as the issuer still needs a person."""

import json
from decimal import Decimal
from pathlib import Path

from warthoth_api.check_revision_document import check_revision_document

F1 = json.loads((Path(__file__).parents[2] / "schemas/invoice-extraction/examples/f1-two-rates.json").read_text("utf-8"))


def test_a_correction_does_not_hide_the_tax_office():
    office = {"name": "Dirección de Impuestos y Aduanas Nacionales", "tax_id": None}
    codes = [reason["code"] for reason in check_revision_document(F1 | {"issuer": office}, Decimal("1"))[1]]
    assert "issuer_is_tax_authority" in codes
    assert check_revision_document(F1, Decimal("1"))[1] == []
