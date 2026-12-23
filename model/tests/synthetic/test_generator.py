"""Tests of the fictional invoice generator."""

import json
import re
from decimal import Decimal
from html.parser import HTMLParser

import pytest

from warthoth_lab.contract.list_contract_errors import list_contract_errors
from warthoth_lab.synthetic.build_document import build_document
from warthoth_lab.synthetic.compute_check_digit import compute_check_digit
from warthoth_lab.synthetic.compute_page_breaks import compute_page_breaks
from warthoth_lab.synthetic.list_country_parties import list_country_parties
from warthoth_lab.synthetic.list_country_styles import list_country_styles
from warthoth_lab.synthetic.list_layouts import list_layouts
from warthoth_lab.synthetic.list_parties import list_parties
from warthoth_lab.synthetic.list_products import list_products
from warthoth_lab.synthetic.render_page_images import render_page_images
from warthoth_lab.synthetic.list_wording import list_wording

SEEDS = (7, 11, 2026)
DOCUMENTS = [build_document(seed, index) for seed in SEEDS for index in range(len(list_layouts()) * 6)]
MONTHS = ["ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]
MONEY = re.compile(r"\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?(?!\d|-\d)")


class PageReader(HTMLParser):
    """Collect the visible text of a page and the text of each labelled element."""

    def __init__(self):
        """Start with an empty page."""
        super().__init__()
        self.fields, self.visible, self.unlabelled, self.stack = {}, [], [], []
        self.current = None

    def handle_starttag(self, tag, attributes):
        """Enter a labelled element or a hidden one."""
        if tag in ("meta", "br"):
            return
        self.stack.append(tag)
        pointer = dict(attributes).get("data-field")
        if pointer:
            assert pointer not in self.fields, f"printed twice: {pointer}"
            self.current = pointer
            self.fields[pointer] = ""

    def handle_endtag(self, tag):
        """Leave an element."""
        self.stack.pop()
        self.current = None

    def handle_data(self, data):
        """Store visible text."""
        if "style" in self.stack:
            return
        self.visible.append(data)
        if self.current:
            self.fields[self.current] += data
        else:
            self.unlabelled.append(data)


def read_page(page: str) -> PageReader:
    """Parse one page."""
    reader = PageReader()
    reader.feed(page)
    return reader


def renumber_taxes(fields: dict) -> dict:
    """Number document taxes by their order among the printed ones, as the label does."""
    printed = sorted({int(pointer.split("/")[2]) for pointer in fields if pointer.startswith("/header_taxes/")})
    return {
        re.sub(r"^/header_taxes/(\d+)", lambda match: f"/header_taxes/{printed.index(int(match[1]))}", pointer): text
        for pointer, text in fields.items()
    }


def list_leaves(value, pointer=""):
    """List every leaf of a label with its JSON Pointer."""
    if isinstance(value, dict):
        return [leaf for key, child in value.items() for leaf in list_leaves(child, f"{pointer}/{key}")]
    if isinstance(value, list):
        return [leaf for key, child in enumerate(value) for leaf in list_leaves(child, f"{pointer}/{key}")]
    return [(pointer, value)]


def read_printed_value(pointer: str, text: str, label_value: str, layout: dict) -> str:
    """Turn printed text back into a contract value, independently of the generator formatting."""
    field = pointer.rsplit("/", 1)[1]
    wording = list_wording()[layout["wording"]]
    if pointer == "/family":
        return next(family for family in ("invoice", "credit_note", "debit_note") if wording[family] == text)
    if field == "code" and "/product_code" not in pointer:
        return next((code for code in ("RET_FUENTE", "RET_ICA", "RET_IVA") if wording[code] == text), text)
    if field in ("issue_date", "due_date"):
        parts = re.split(r" de |[/-]", text)
        if len(parts[0]) == 4:
            return "-".join(parts)
        day, month, year = parts
        month = int(month) if month.isdigit() else MONTHS.index(month[:3]) + 1
        return f"{year}-{month:02d}-{int(day):02d}"
    if field in ("quantity", "unit_price", "discount", "taxable_base", "line_total", "amount", "rate", "subtotal",
                 "discount_total", "charge_total", "tax_total", "withholding_total", "grand_total"):
        thousands, mark = (".", ",") if layout["number_style"] == "latin" else (",", ".")
        value = text.replace(thousands, "").replace(mark, ".")
        if field == "rate" and label_value != value:
            return format((Decimal(value) / 10).normalize(), "f")
        return value
    return text


@pytest.mark.parametrize("layout", [layout["id"] for layout in list_layouts()])
def test_label_equals_printed_text(layout):
    """Every label value is on the page and every field off the page is null."""
    documents = [document for document in DOCUMENTS if document["layout"]["id"] == layout]
    assert documents
    for document in documents:
        reader = read_page(document["html"])
        leaves = dict(list_leaves(document["label"]))
        fields = renumber_taxes(reader.fields)
        for pointer, value in leaves.items():
            if pointer == "/schema_version" or pointer.endswith("/is_withholding"):
                continue
            source = pointer
            if re.fullmatch(r"/lines/\d+/taxes/0/taxable_base", pointer):
                source = pointer.replace("/taxes/0", "")
            if value is None:
                assert source not in fields, pointer
            else:
                assert source in fields, pointer
                assert read_printed_value(source, fields[source], value, document["layout"]) == value, pointer
        assert set(fields) <= set(leaves)


def test_omitted_columns_are_null():
    """A layout without a column or total never labels it."""
    columns = {"number": "printed_line_number", "code": "product_code", "description": "description",
               "quantity": "quantity", "unit": "unit", "unit_price": "unit_price", "discount": "discount",
               "base": "taxable_base", "line_total": "line_total"}
    for document in DOCUMENTS:
        layout, label = document["layout"], document["label"]
        for column, field in columns.items():
            if column not in layout["columns"]:
                assert all(line[field] is None for line in label["lines"])
        if "tax" not in layout["columns"]:
            assert all(not line["taxes"] for line in label["lines"])
        for field, value in label["totals"].items():
            if field not in layout["totals"]:
                assert value is None


def test_only_net_payable_is_printed_without_label():
    """No amount appears outside a labelled element except the net payable."""
    for document in DOCUMENTS:
        unlabelled = " ".join(read_page(document["html"]).unlabelled)
        assert len(MONEY.findall(unlabelled)) <= int(document["layout"]["has_net_payable"]), document["id"]


def test_labels_pass_contract():
    """Every label is valid for the contract."""
    for document in DOCUMENTS:
        assert list_contract_errors(document["label"]) == [], document["id"]


def test_totals_add_up():
    """Lines, taxes and totals agree wherever they are printed."""
    for document in DOCUMENTS:
        label, layout = document["label"], document["layout"]
        totals = {field: Decimal(value) for field, value in label["totals"].items() if value is not None}
        for line in label["lines"]:
            if line["quantity"] and line["unit_price"] and line["taxable_base"]:
                gross = Decimal(line["quantity"]) * Decimal(line["unit_price"]) - Decimal(line["discount"] or 0)
                assert abs(gross - Decimal(line["taxable_base"])) <= 1
            for tax in line["taxes"]:
                if tax["amount"] and line["line_total"] and line["taxable_base"]:
                    assert Decimal(line["taxable_base"]) + Decimal(tax["amount"]) == Decimal(line["line_total"])
        charge = totals.get("charge_total", 0)
        if "subtotal" in totals and "tax_total" in totals:
            assert totals["subtotal"] + totals["tax_total"] + charge == totals["grand_total"]
        added = [tax for tax in label["header_taxes"] if not tax["is_withholding"]]
        withheld = [tax for tax in label["header_taxes"] if tax["is_withholding"]]
        if added and "tax_total" in totals:
            assert sum(Decimal(tax["amount"]) for tax in added) == totals["tax_total"]
        if "withholding_total" in totals:
            assert sum(Decimal(tax["amount"]) for tax in withheld) == totals["withholding_total"]
        if layout["columns"].count("base") and "subtotal" in totals:
            assert sum(Decimal(line["taxable_base"]) for line in label["lines"]) == totals["subtotal"]
        for tax in withheld:
            if tax["code"] == "RET_IVA" and tax["taxable_base"] and "tax_total" in totals:
                vat = sum(Decimal(other["amount"]) for other in added if other["code"] == "IVA")
                assert Decimal(tax["taxable_base"]) == vat
                assert abs(Decimal(tax["amount"]) - vat * Decimal("0.15")) <= Decimal("0.5")


def test_same_seed_same_document():
    """Facts, layout and label repeat with the seed."""
    for index in range(20):
        first, second = build_document(7, index), build_document(7, index)
        assert first == second
    assert build_document(7, 0)["label"] != build_document(8, 0)["label"]


def test_splits_are_isolated():
    """Layouts and companies never cross splits."""
    numbers = {split: {party["number"] for party in list_parties(split)} for split in ("train", "validation", "test")}
    assert not numbers["train"] & numbers["validation"]
    assert not numbers["train"] & numbers["test"]
    assert not numbers["validation"] & numbers["test"]
    assert len({layout["id"] for layout in list_layouts()}) >= 12
    for document in DOCUMENTS:
        assert document["split"] == document["layout"]["split"]
        assert document["groups"]["issuer"] in numbers[document["split"]]


def test_mix_covers_requirements():
    """Multi line documents dominate and every family, tax and currency appears."""
    labels = [document["label"] for document in DOCUMENTS]
    assert sum(len(label["lines"]) > 1 for label in labels) > len(labels) / 2
    assert any(len(label["lines"]) > 25 for label in labels)
    assert {label["family"] for label in labels} == {"invoice", "credit_note", "debit_note"}
    assert {tax["code"] for label in labels for tax in label["header_taxes"]} == {
        "IVA", "INC", "RET_FUENTE", "RET_ICA", "RET_IVA"}
    assert {label["header"]["currency"] for label in labels} == {"COP", "USD", None}


def test_check_digit():
    """The check digit follows the modulo 11 weights."""
    assert compute_check_digit("800197268") == 4


def test_page_breaks_never_cut_a_block():
    """Slices cover the page and no block is divided."""
    blocks = [(100 + row * 25, 125 + row * 25) for row in range(80)]
    slices = compute_page_breaks(2100, 800, blocks, 50)
    assert slices[0][0] == 0 and slices[-1][1] == 2100 and len(slices) == 3
    assert all(not top < end < bottom for _, end in slices for top, bottom in blocks)


def test_rendered_pages_and_manifest(tmp_path):
    """Every labelled element is visible and images are repeatable."""
    sync_api = pytest.importorskip("playwright.sync_api")
    from warthoth_lab.synthetic.generate_dataset import generate_dataset

    with sync_api.sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()
        mixed = [build_document(31, index, True) for index in range(60)]
        for document in DOCUMENTS[: len(list_layouts()) * 2] + mixed:
            page.set_viewport_size({"width": document["layout"]["width"], "height": 800})
            render_page_images(page, document["html"], document["layout"], 1)
            clipped = page.evaluate("""() => [...document.querySelectorAll('[data-field]')].filter(element => {
                const box = element.getBoundingClientRect();
                return !box.width || box.left < 0 || box.right > document.body.clientWidth + 0.5;
            }).map(element => element.dataset.field)""")
            assert clipped == [], document["id"]
        browser.close()

    outputs = [tmp_path / "first", tmp_path / "second"]
    for output in outputs:
        assert generate_dataset(3, 7, output, variants=2) == 6
    manifests = [(output / "manifest.jsonl").read_text(encoding="utf-8") for output in outputs]
    assert manifests[0] == manifests[1]
    for record in map(json.loads, manifests[0].splitlines()):
        assert {"id", "images", "reference", "split", "layout", "degradation", "seed", "groups"} <= set(record)
        for image in record["images"]:
            assert (outputs[0] / image).read_bytes() == (outputs[1] / image).read_bytes()


def test_product_pools_are_large_and_disjoint():
    """Every split has enough descriptions and no head noun crosses splits."""
    pools = {split: list_products(split) for split in ("train", "validation", "test")}
    for split, minimum in (("train", 1500), ("validation", 200), ("test", 300)):
        assert len(set(pools[split])) == len(pools[split]) >= minimum
    heads = {split: {text.split()[0].casefold() for text in pool} for split, pool in pools.items()}
    words = {split: set(re.findall(r"\w+", " ".join(pool).casefold())) for split, pool in pools.items()}
    for split in pools:
        for other in pools.keys() - {split}:
            assert not heads[split] & words[other]
    assert any(text.isupper() for text in pools["train"]) and any('"' in text for text in pools["train"])


def test_train_company_pool():
    """Train companies are many, unique, reserved and apart from the other splits."""
    train = list_parties("train")
    assert len(train) == len({party["name"].casefold() for party in train}) == len({p["number"] for p in train}) == 800
    assert all(party["number"].startswith("990") for party in train)
    others = {party["name"].casefold() for split in ("validation", "test") for party in list_parties(split)}
    assert not others & {party["name"].casefold() for party in train}


def test_only_train_look_varies():
    """Train documents change their look by seed; the other layouts stay as defined."""
    defined = {layout["id"]: layout for layout in list_layouts()}
    looks = set()
    for document in DOCUMENTS:
        layout = document["layout"]
        original = defined[layout["id"]]
        if layout["split"] != "train":
            assert layout == original
            continue
        assert layout["wording"] < len(list_wording())
        if layout["table"] == "ticket":
            assert (layout["font"], layout["width"], layout["font_size"]) == (
                original["font"], original["width"], original["font_size"])
        looks.add((layout["id"], layout["wording"], layout["font"], layout["date_style"], layout["number_style"]))
    assert len(looks) > 40
    assert len(list_wording()) >= 7
    for layout in defined.values():
        assert layout["split"] == "train" or layout["wording"] < 3


def test_wording_sets_are_complete():
    """Each set names every field and keeps titles and withholdings distinct."""
    for wording in list_wording():
        assert set(wording) == set(list_wording()[0])
        for keys in (("invoice", "credit_note", "debit_note"), ("RET_FUENTE", "RET_ICA", "RET_IVA")):
            assert len({wording[key] for key in keys}) == 3


def test_numbers_codes_and_quantities_vary():
    """Document numbers, product codes and decimal quantities take several shapes."""
    labels = [document["label"] for document in DOCUMENTS]
    numbers = [label["header"]["number"] for label in labels]
    codes = [line["product_code"] for label in labels for line in label["lines"] if line["product_code"]]
    places = {len(line["quantity"].partition(".")[2])
              for label in labels for line in label["lines"] if line["quantity"]}
    assert places == {0, 1, 2, 3}
    assert any(number.isdigit() for number in numbers) and any("-" in number for number in numbers)
    assert any(code.isdigit() and len(code) == 13 for code in codes)
    assert any(code.isdigit() and len(code) < 13 for code in codes) and any(not code.isdigit() for code in codes)


def test_countries_are_labelled_as_printed():
    """Foreign documents print their own currency, tax id, tax name and amounts, and only Colombia its own fields."""
    documents = [build_document(31, index, True) for index in range(420)]
    assert len({document["country"] for document in documents}) == 20
    for document in documents:
        label, layout = document["label"], document["layout"]
        assert list_contract_errors(label) == [], document["id"]
        fields = read_page(document["html"]).fields
        for field, value in document["country_values"].items():
            assert fields.get(f"/country_values/{field}") == value
        if document["country"] == "CO":
            continue
        assert document["country_values"] == {}
        assert fields["/issuer/tax_id"] == label["issuer"]["tax_id"]
        marks = {"latin": (".", ","), "us": (",", "."), "space": ("\u00a0", ",")}[layout["number_style"]]
        for field, value in label["totals"].items():
            if value is not None:
                assert fields[f"/totals/{field}"].replace(marks[0], "").replace(marks[1], ".") == value
        assert all(text == document["tax_name"] for pointer, text in fields.items()
                   if re.search(r"taxes/\d+/code$", pointer))


def test_foreign_companies_never_cross_splits():
    """Names and tax ids of one country are divided between the splits."""
    for country in list_country_styles():
        pools = [list_country_parties(country, split) for split in ("train", "validation", "test")]
        for field in ("number", "name"):
            values = [{party[field].casefold() for party in pool} for pool in pools]
            assert not (values[0] & values[1] or values[0] & values[2] or values[1] & values[2])


def test_third_parties_are_printed_but_never_labelled():
    """The tax authority and the software provider are on some pages and in no label."""
    printed = 0
    for index in range(200):
        document = build_document(31, index, True)
        unlabelled = " ".join(read_page(document["html"]).unlabelled)
        printed += any(name in unlabelled for name in ("Tributos de Fantasía", "Impuestos de Ensueño",
                                                       "Tributaria Imaginaria", "Imaginary Revenue", "Proveedor"))
        assert document["label"]["issuer"]["name"] != document["label"]["receiver"]["name"]
    assert printed > 40


def test_hard_cases_print_what_the_label_says():
    """Coded units and long tables are labelled as printed, notes never are, and test documents do not change."""
    has_code = has_long_table = has_notes = False
    for index in range(120):
        document = build_document(77, index, True, True)
        if document["layout"]["split"] == "test":
            assert document == build_document(77, index, True)
            continue
        lines = document["label"]["lines"]
        assert not list_contract_errors(document["label"])
        if document["layout"].get("has_unit_codes"):
            has_code = True
            assert all(f'>{line["unit"]}<' in document["html"] for line in lines)
        has_long_table |= len(lines) > 30
        has_notes |= bool(document["layout"].get("note_count"))
    assert has_code and has_long_table and has_notes
