"""Tests of the teacher labels, with fictional data only."""

import copy
import json

import pytest

from warthoth_lab.inference.build_contract_document import build_contract_document
from warthoth_lab.inference.build_standard_prompt import build_standard_prompt
from warthoth_lab.inference.build_typed_template import build_typed_template
from warthoth_lab.teachers.build_teacher_consensus import build_teacher_consensus
from warthoth_lab.teachers.complete_training_row import complete_training_row
from warthoth_lab.teachers.measure_teacher_accuracy import measure_teacher_accuracy
from warthoth_lab.teachers.select_teacher_sample import select_teacher_sample
from warthoth_lab.training.build_standard_example import build_standard_example

READING = "Tienda Luna No. A-7  Pan 2 x 5.00 10.00  Leche 1 x 4.00 4.00  Total 14.00"
OMITTED = ["receiver", "lines.quantity", "lines.unit_price", "lines.taxes", "header_taxes"]


@pytest.fixture
def document():
    """Build a fictional receipt as a teacher would read it."""
    lines = [{"description": "Pan", "quantity": "2", "unit_price": "5.00", "line_total": "10.00"},
             {"description": "Leche", "quantity": "1", "unit_price": "4.00", "line_total": "4.00"}]
    return build_contract_document({"family": "invoice", "header": {"number": "A-7"}, "lines": lines,
                                    "issuer": {"name": "Tienda Luna"}, "totals": {"grand_total": "14.00"}}, True)


@pytest.fixture
def row(document):
    """Build a training row without the annotation of some fields."""
    reference = copy.deepcopy(document)
    for line in reference["lines"]:
        line.update(quantity=None, unit_price=None)
    return {"id": "rb-1", "split": "train", "reference": reference, "omitted_fields": OMITTED, "country": None}


def test_agreed_fields_are_added_and_asked_for(document, row):
    """Fields both teachers read and the page shows become part of the question and the answer."""
    completed = complete_training_row(row, build_teacher_consensus(document, copy.deepcopy(document), READING))
    assert completed["reference"]["lines"][0]["quantity"] == "2"
    assert {"lines.quantity", "lines.unit_price"} <= set(completed["teacher_fields"])
    assert not {"lines.quantity", "receiver.name"} & set(completed["omitted_fields"])
    prompt, answer = build_standard_example(completed, "")
    assert '"quantity"' in prompt and '"quantity":"2"' in answer
    assert row["reference"]["lines"][0]["quantity"] is None


def test_disagreement_and_unprinted_values_stay_omitted(document, row):
    """One different line, or a value the reader did not see, keeps the field out."""
    other = copy.deepcopy(document)
    other["lines"][1]["quantity"] = "7"
    completed = complete_training_row(row, build_teacher_consensus(document, other, READING))
    assert "lines.quantity" in completed["omitted_fields"] and "lines.unit_price" in completed["teacher_fields"]
    completed = complete_training_row(row, build_teacher_consensus(document, document, READING.replace("5.00", "")))
    assert "lines.unit_price" in completed["omitted_fields"]


def test_two_empty_answers_do_not_confirm_an_essential_field(document):
    """An optional field may be absent, but nobody teaches an invoice without date."""
    scalars = build_teacher_consensus(document, copy.deepcopy(document), READING)["scalars"]
    assert "header.issue_date" not in scalars and scalars["header.due_date"] is None


def test_annotation_and_arithmetic_have_the_last_word(document, row):
    """Lines that contradict the annotation, or amounts that do not add up, are not taught."""
    wrong = copy.deepcopy(document)
    wrong["lines"][0]["line_total"] = "5.00"
    completed = complete_training_row(row, build_teacher_consensus(wrong, wrong, READING))
    assert not [unit for unit in completed["teacher_fields"] if unit.startswith("lines.")]
    assert completed["reference"]["lines"] == row["reference"]["lines"]
    without_lines = {**row, "reference": {**row["reference"], "lines": []}, "omitted_fields": ["lines"]}
    completed = complete_training_row(without_lines, build_teacher_consensus(wrong, wrong, READING))
    assert completed["omitted_fields"] == ["lines"] and completed["reference"]["lines"] == []
    completed = complete_training_row(without_lines, build_teacher_consensus(document, document, READING))
    assert len(completed["reference"]["lines"]) == 2 and "lines" not in completed["omitted_fields"]


def test_accuracy_counts_only_known_fields(document, row):
    """The report compares annotated fields and ignores the rest."""
    wrong = copy.deepcopy(document)
    wrong["header"]["number"] = "A-1"
    consensus = {"rb-1": build_teacher_consensus(document, wrong, READING)}
    report = measure_teacher_accuracy([row], {"one": {"rb-1": document}, "two": {"rb-1": wrong}}, consensus)
    assert report["one"]["header.number"] == [1, 1] and report["two"]["header.number"] == [0, 1]
    assert "header.number" not in report["agreement"] and "lines.quantity" not in report["one"]
    assert report["agreement"]["lines.line_total"] == [2, 2]


def test_sample_only_takes_training_documents():
    """Validation and test documents never reach a teacher."""
    rows = [{"id": f"{source}-{index}", "split": split} for source in ("rb", "pt")
            for index, split in enumerate(("train", "validation", "test", "train"))]
    sample = select_teacher_sample(rows, {"rb": 5, "pt": 1})
    assert sorted(row["id"] for row in sample if row["id"][:2] == "rb") == ["rb-0", "rb-3"]
    assert len(sample) == 3 and {row["split"] for row in sample} == {"train"}


def test_typed_template_has_the_prompt_fields():
    """Both kinds of teacher are asked for the same fields."""
    prompt = build_standard_prompt("")
    assert all(f'"{name}"' in prompt for name in [*build_typed_template(), *build_typed_template()["lines"][0]])


def test_teacher_answers_with_other_capitals_and_printed_amounts_are_read(tmp_path):
    from warthoth_lab.teachers.load_teacher_answers import load_teacher_answers
    answer = {"Issuer": "Papel Fantasma S.A.S.", "Receiver": {"Name": "Tienda Quimera", "Tax_ID": "000111"},
              "lines": [{"description": "Resma", "unit_price": "1.234,50"}]}
    (tmp_path / "t-extract-0.jsonl").write_text(json.dumps({"id": "a", "output": json.dumps(answer)}) + "\n")
    document = load_teacher_answers(tmp_path, "t")["a"]
    assert document["issuer"] == {"name": "Papel Fantasma S.A.S.", "tax_id": None}
    assert document["receiver"] == {"name": "Tienda Quimera", "tax_id": "000111"}
    assert document["lines"][0]["unit_price"] == "1234.50"


@pytest.mark.parametrize("text", ['{"a": [{"b": "]"}, {"c": 1], "d": 2}', '{"a": [{"b": "]"}, {"c": 1}]], "d": 2}\n```'])
def test_a_wrong_bracket_does_not_lose_the_answer(text):
    from warthoth_lab.teachers.repair_json_brackets import repair_json_brackets
    assert json.loads(repair_json_brackets(text)) == {"a": [{"b": "]"}, {"c": 1}], "d": 2}
