"""Checks of the training examples in the standard format."""

import json
from pathlib import Path

import pytest

from warthoth_lab.standard.map_standard_field import map_standard_field
from warthoth_lab.training.build_standard_example import build_standard_example

F1 = json.loads((Path(__file__).parents[3] / "schemas/invoice-extraction/examples/f1-two-rates.json").read_text(encoding="utf-8"))


def collect_keys(value: object, prefix: str = "") -> set[str]:
    """Collect the dotted keys of nested objects."""
    if isinstance(value, list):
        return set().union(*(collect_keys(item, prefix) for item in value)) if value else set()
    if not isinstance(value, dict):
        return set()
    return {f"{prefix}{name}" for name in value}.union(
        *(collect_keys(item, f"{prefix}{name}.") for name, item in value.items()))


def read_template(prompt: str) -> dict:
    """Read the JSON template inside a prompt."""
    return json.loads(prompt[prompt.index("{"):prompt.rindex("}") + 1])


@pytest.mark.parametrize("omitted", [[], ["header.due_date", "lines.taxes.code", "lines.line_total", "totals.tax_total"],
                                     ["family", "receiver", "header_taxes", "lines"]])
def test_answer_has_the_fields_the_prompt_asks_for(omitted):
    row = {"id": "a", "reference": F1, "country": "CO", "country_values": {"cufe": "abc"}, "omitted_fields": omitted}
    prompt, answer = build_standard_example(row, "Read.")
    assert "Country: CO" in prompt
    # The prompt also offers the field of the notes, because the type is unknown before reading.
    assert collect_keys(read_template(prompt)) - {"country_fields.cude"} == collect_keys(json.loads(answer))
    assert json.loads(answer)["country_fields"] == {"cufe": "abc", "dian_resolution": None}


def test_unknown_values_are_never_asked_for():
    prompt, answer = build_standard_example({"id": "a", "reference": F1}, "Read.")
    assert "Country: not given" in prompt and not {"country", "country_fields"} & set(json.loads(answer))


def test_some_prompts_hide_a_known_country():
    prompts = [build_standard_example({"id": str(number), "reference": F1, "country": "MX"}, "Read.")
               for number in range(200)]
    hidden = sum("not given" in prompt for prompt, _ in prompts)
    assert 30 < hidden < 90 and all(json.loads(answer)["country"] == "MX" for _, answer in prompts)


def test_colombian_prompts_also_hide_the_country():
    """Hiding skipped every country with its own fields, so v0.2 never learned to recognise Colombia."""
    hidden = [(prompt, json.loads(answer)) for prompt, answer in (
        build_standard_example({"id": str(number), "reference": F1, "country": "CO", "country_values": {"cufe": "abc"}},
                               "Read.") for number in range(200)) if "not given" in prompt]
    assert 30 < len(hidden) < 90
    assert all(answer["country"] == "CO" and answer["country_fields"] == {} for _, answer in hidden)
    assert all(read_template(prompt)["country_fields"] == {} for prompt, _ in hidden)


def test_field_names():
    assert map_standard_field("header.number") == ["number"]
    assert map_standard_field("lines.line_total") == ["lines.total"]
    assert map_standard_field("lines.taxes.code") == ["lines.taxes.type", "lines.taxes.name"]
    assert map_standard_field("header_taxes") == ["taxes"] and map_standard_field("lines") == ["lines"]


def test_trained_answer_returns_to_the_reference():
    """The answer learned for every country, read back, is the reference it was built from."""
    from warthoth_lab.inference.build_contract_document import build_contract_document
    from warthoth_lab.inference.rename_standard_answer import rename_standard_answer
    from warthoth_lab.synthetic.build_document import build_document

    for index in range(120):
        document = build_document(5, index, True)
        row = {**document, "reference": document["label"]}
        prompt, answer = build_standard_example(row, "Read")
        answer = json.loads(answer)
        assert answer["country"] == document["country"]
        is_declared = "not given" not in prompt
        assert answer["country_fields"] == (document["country_values"] if is_declared else {})
        assert '"cude"' in prompt or document["country"] != "CO" or not is_declared
        assert build_contract_document(rename_standard_answer(answer), True) == document["label"]
