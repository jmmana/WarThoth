"""Checks of the conversion of IDSEM electricity bills and of the wrapped ZIP, with invented values."""

import io
import zipfile

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.public_data.build_certain_date import build_certain_date
from warthoth_lab.public_data.convert_idsem_label import convert_idsem_label
from warthoth_lab.public_data.list_wrapped_zip_members import list_wrapped_zip_members
from warthoth_lab.public_data.read_wrapped_zip_member import read_wrapped_zip_member

_LABEL = {"B1": "Persona Inventada", "B2": "00000000X", "C1": "Luz Imaginaria, S.L.", "C2": "B00000000",
          "F1": "AA1", "F3": "07 de marzo de 2026", "F3p": "07.03.2026", "F3s": "07/03/2026", "J1": "10,00",
          "J2": "90,00", "J3": "100,00", "M4": "2,00", "N1": "5,0000", "N2": "5,00", "J4": "107,00", "N7": "105,00",
          "N6": "10", "N8": "10,50", "N4": "21", "N5": "0,42", "J5": "117,92"}
_FIRST = "Luz Imaginaria, S.L. B00000000 AA1 07 de marzo de 2026 Persona Inventada 00000000X TOTAL 117,92 €"
_SECOND = "100,00 5,0000 % 5,00 10% 105,00 10,50 21 % 2,00 0,42"


def test_bill_keeps_the_pages_that_print_its_values():
    reference, omitted, pages = convert_idsem_label(_LABEL, [_FIRST, "advertising", _SECOND])
    assert list_contract_errors(reference) == [] and pages == [1, 3]
    assert reference["header"]["issue_date"] == "2026-03-07" and reference["totals"]["grand_total"] == "117.92"
    assert [tax["amount"] for tax in reference["header_taxes"]] == ["5.00", "10.50", "0.42"]
    assert "lines" in omitted and "totals.tax_total" in omitted


def test_bill_with_a_wrong_sum_or_a_value_not_printed_is_dropped():
    assert convert_idsem_label(_LABEL | {"J5": "120,00"}, [_FIRST, _SECOND]) is None
    assert convert_idsem_label(_LABEL, [_FIRST]) is None
    # Only the numeric print is on the page, and day and month could be swapped.
    assert convert_idsem_label(_LABEL, [_FIRST.replace("07 de marzo de 2026", "07/03/2026"), _SECOND]) is None


def test_certain_date():
    assert build_certain_date(25, 4, 26) == "2026-04-25" and build_certain_date(4, 4, 2026) == "2026-04-04"
    assert build_certain_date(4, 8, 2026) is None and build_certain_date(31, 2, 2026) is None


def test_member_is_found_after_four_gigabytes(tmp_path):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("a/b.json", "{}")
    path = tmp_path / "wrapped.zip"
    with path.open("wb") as file:
        # A sparse file: the offsets of the directory are now short by 4 GB.
        file.seek(1 << 32)
        file.write(buffer.getvalue())
    members = list_wrapped_zip_members(path)
    with path.open("rb") as file:
        assert read_wrapped_zip_member(file, "a/b.json", members["a/b.json"]) == b"{}"
