"""Checks of the listing of katanaml invoices, with invented values."""

import json
import sys
from types import SimpleNamespace

import pytest

from warthoth_lab.public_data.list_katanaml_invoices import list_katanaml_invoices


@pytest.mark.parametrize("date,gross,count,issue_date", [("03/25/2026", "11,00", 1, "2026-03-25"),
                                                         ("04/08/2026", "11,00", 1, None),
                                                         ("03/25/2026", "12,00", 0, None)])
def test_katanaml_keeps_certain_dates_and_correct_sums(tmp_path, monkeypatch, date, gross, count, issue_date):
    label = {"header": {"invoice_no": "1", "invoice_date": date, "seller_tax_id": "2", "client_tax_id": "3"},
             "items": [{"item_desc": "Cosa", "item_qty": "1,00", "item_net_price": "10,00",
                        "item_net_worth": "10,00", "item_vat": "10%", "item_gross_worth": "11,00"}],
             "summary": {"total_net_worth": "10,00", "total_vat": "1,00", "total_gross_worth": gross}}
    rows = [{"image": {"bytes": b"x"}, "ground_truth": json.dumps({"gt_parse": value})} for value in (label, {})]
    # The parquet reader is replaced, because the tests run without pyarrow.
    batch = SimpleNamespace(to_pylist=lambda: rows)
    fake = SimpleNamespace(ParquetFile=lambda path: SimpleNamespace(iter_batches=lambda **options: [batch]))
    monkeypatch.setitem(sys.modules, "pyarrow", SimpleNamespace(parquet=fake))
    monkeypatch.setitem(sys.modules, "pyarrow.parquet", fake)
    (tmp_path / "train-0.parquet").write_bytes(b"")
    documents = list(list_katanaml_invoices(tmp_path))
    assert len(documents) == count
    if count:
        assert documents[0]["reference"]["header"]["issue_date"] == issue_date
