"""Tests of the contrast cases of the fictional invoice generator."""

import hashlib
import json
from collections import Counter
from decimal import Decimal

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.synthetic.build_contrast_parties import build_contrast_parties
from warthoth_lab.synthetic.build_document import build_document
from warthoth_lab.synthetic.compute_page_breaks import compute_page_breaks
from warthoth_lab.synthetic.format_date import format_date
from warthoth_lab.synthetic.format_decimal import format_decimal
from warthoth_lab.synthetic.list_authority_names import list_authority_names
from warthoth_lab.synthetic.list_contrast_layouts import list_contrast_layouts
from warthoth_lab.synthetic.list_layouts import list_layouts
from warthoth_lab.synthetic.render_page_images import render_page_images

from test_generator import list_leaves, read_page, renumber_taxes

DOCUMENTS = [build_document(501, index, True, True, True) for index in range(520)]
# Digests of 280 documents taken before the contrast cases existed.
DIGESTS = {
    (7, False, False): "7c680f6dda8a55b485918311bd3fbaddf08d4d3a754bb5f446aa93442d8ca124",
    (31, True, False): "39a2e997b44e9834fa79d377259ae571c969ce758782e5fa5c05aafc2a261058",
    (401, True, True): "18e8baa30686125ffd7b9c29e7651d24da8a3e8f2c4226819ad9116b02826638",
}
AMOUNTS = ("quantity", "unit_price", "discount", "taxable_base", "line_total", "amount", "subtotal",
           "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total")


@pytest.mark.parametrize("recipe", DIGESTS)
def test_option_off_changes_nothing(recipe):
    """Older recipes and sealed test documents repeat byte for byte."""
    seed, has_countries, has_hard_cases = recipe
    digest = hashlib.sha256()
    for index in range(280):
        document = build_document(seed, index, has_countries, has_hard_cases)
        digest.update(json.dumps(document, sort_keys=True, ensure_ascii=False).encode())
    assert digest.hexdigest() == DIGESTS[recipe]


def test_designs_are_new_and_reserved():
    """Twelve designs train, three only validate and no test document is built."""
    added = list_contrast_layouts()
    assert Counter(layout["split"] for layout in added) == {"train": 12, "validation": 3}
    assert not {layout["id"] for layout in added} & {layout["id"] for layout in list_layouts()}
    assert {document["split"] for document in DOCUMENTS} == {"train", "validation"}
    assert {layout["id"] for layout in added} <= {document["layout"]["id"] for document in DOCUMENTS}


def test_contrast_labels_are_printed():
    """Every label passes the contract and matches the text of its element."""
    for document in DOCUMENTS:
        label, layout = document["label"], document["layout"]
        assert list_contract_errors(label) == [], document["id"]
        fields = renumber_taxes(read_page(document["html"]).fields)
        language = layout.get("language", "es")
        for pointer, value in list_leaves(label):
            if pointer == "/schema_version" or pointer.endswith("/is_withholding"):
                continue
            source = pointer.replace("/taxes/0", "") if pointer.endswith("/taxes/0/taxable_base") else pointer
            if value is None:
                assert source not in fields, (document["id"], pointer)
                continue
            text, field = fields[source], pointer.rsplit("/", 1)[1]
            if field in AMOUNTS:
                assert text == format_decimal(value, layout["number_style"]), (document["id"], pointer)
            elif field == "rate":
                rate = Decimal(text.replace(",", "."))
                assert Decimal(value) in (rate, rate / 10), (document["id"], pointer)
            elif field in ("issue_date", "due_date"):
                assert text == format_date(value, layout["date_style"], language)
            elif pointer != "/family" and field != "code":
                assert text == value, (document["id"], pointer)


def test_contrast_totals_reconcile():
    """Totals, taxes and withholdings add up, and the net payable subtracts them."""
    for document in DOCUMENTS:
        label, layout = document["label"], document["layout"]
        totals = {field: Decimal(value) for field, value in label["totals"].items() if value is not None}
        if {"subtotal", "tax_total", "grand_total"} <= totals.keys():
            assert totals["subtotal"] + totals["tax_total"] + totals.get("charge_total", 0) == totals["grand_total"]
        withheld = [tax for tax in label["header_taxes"] if tax["is_withholding"]]
        total = sum((Decimal(tax["amount"]) for tax in withheld), Decimal(0))
        if "withholding_total" in totals:
            assert totals["withholding_total"] == total, document["id"]
        for tax in withheld:
            if tax["taxable_base"] and tax["rate"]:
                exact = Decimal(tax["taxable_base"]) * Decimal(tax["rate"]) / 100
                assert abs(exact - Decimal(tax["amount"])) <= Decimal("0.5"), document["id"]
        if layout["has_net_payable"] and total:
            net = format_decimal(str(totals["grand_total"] - total), layout["number_style"])
            assert net in " ".join(read_page(document["html"]).unlabelled), document["id"]


def test_outsiders_are_printed_but_never_labelled():
    """The authority's tax id is on the page, mostly without its name, and no label holds it."""
    names = {name.casefold() for language in ("es", "en", "fr", "de", "it", "pt")
             for split in ("train", "validation") for name in list_authority_names(language, split)}
    forms, places = Counter(), Counter()
    for document in DOCUMENTS:
        layout, label = document["layout"], document["label"]
        outsiders = build_contrast_parties(document["seed"], layout.get("language", "es"), layout["split"],
                                           document["country"])
        unlabelled = " ".join(read_page(document["html"]).unlabelled).casefold()
        assert not {(label[role]["name"] or "").casefold() for role in ("issuer", "receiver")} & names
        authority = outsiders["authority"]
        if not authority:
            continue
        identity = authority.get("number") or authority["tax_id"]
        assert identity.casefold().replace(".", "") in unlabelled.replace(".", ""), document["id"]
        for role in ("issuer", "receiver"):
            assert identity not in (label[role]["tax_id"] or "").replace(".", "")
        forms[outsiders["form"]] += 1
        places.update(outsiders["places"])
        assert outsiders["acronym"] != "DIAN"
        if outsiders["form"] == "full":
            assert authority["name"].casefold() in unlabelled
        else:
            assert authority["name"].casefold() not in unlabelled, document["id"]
    assert forms["bare"] > forms["acronym"] > forms["full"] > 0
    assert places["last_page"] > sum(forms.values()) / 2 and places["totals"] > sum(forms.values()) * 0.15
    assert not set(list_authority_names("es", "train")) & set(list_authority_names("es", "validation"))


def test_withholding_cases_are_common():
    """Printed, zero, blank and absent withholdings all have a fair share."""
    modes = Counter(document["contrast"]["withholding"] for document in DOCUMENTS)
    assert modes["printed"] > len(DOCUMENTS) * 0.3
    assert min(modes["zero"], modes["blank"], modes["none"]) > len(DOCUMENTS) * 0.07
    for document in DOCUMENTS:
        withheld = [tax for tax in document["label"]["header_taxes"] if tax["is_withholding"]]
        total = document["label"]["totals"]["withholding_total"]
        if document["contrast"]["withholding"] in ("blank", "none"):
            assert not withheld and total is None
        if document["contrast"]["withholding"] == "zero":
            assert all(not Decimal(tax["amount"]) for tax in withheld) and not Decimal(total or 0)


def test_parties_swap_places():
    """Some documents put the receiver first or the two parties side by side."""
    assert {"paired", "receiver_first"} <= {document["contrast"]["parties"] for document in DOCUMENTS}


def test_forced_page_break():
    """A forced break starts a new page even when everything would fit."""
    assert compute_page_breaks(900, 1000, [], 40, (600,)) == [(0, 600), (600, 900)]


def test_contrast_pages_clip_nothing():
    """Every labelled element stays inside the page of every design."""
    sync_api = pytest.importorskip("playwright.sync_api")
    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        for document in DOCUMENTS[:104]:
            render_page_images(page, document["html"], document["layout"], 1)
            clipped = page.evaluate("""() => [...document.querySelectorAll('[data-field]')].filter(element => {
                const box = element.getBoundingClientRect();
                return !box.width || box.left < 0 || box.right > document.body.clientWidth + 0.5;
            }).map(element => element.dataset.field)""")
            assert clipped == [], document["id"]
        browser.close()
