import io
import json
from pathlib import Path

import pytest
from PIL import Image

from warthoth_engine.build_public_result import build_public_result
from warthoth_engine.extract_invoice import extract_invoice
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.is_tax_authority import is_tax_authority
from warthoth_engine.page_reader import Reading
from warthoth_engine.replay_reader import ReplayReader
from warthoth_engine.run_engine_command import run_engine_command

EXAMPLES = Path(__file__).parents[2] / "schemas" / "invoice-extraction" / "examples"
F1 = (EXAMPLES / "f1-two-rates.json").read_text(encoding="utf-8")
F2 = (EXAMPLES / "f2-swapped-line-taxes.json").read_text(encoding="utf-8")


def save_image(path: Path, image_format: str = "PNG", pages: int = 1) -> Path:
    images = [Image.new("RGB", (200, 280), "white") for _ in range(pages)]
    extra = {"save_all": True, "append_images": images[1:]} if pages > 1 else {}
    images[0].save(path, image_format, **extra)
    return path


class RecordingReader(ReplayReader):
    def read_pages(self, images, prompt):
        self.page_sizes = [image.size for image in images]
        return super().read_pages(images, prompt)


@pytest.mark.parametrize("image_format", ["PNG", "JPEG", "PDF"])
def test_correct_invoice_is_accepted(tmp_path, image_format):
    result = extract_invoice(save_image(tmp_path / "page.bin", image_format), ReplayReader(F1))
    assert (result["decision"], result["reasons"], result["failure"]) == ("accepted", [], None)
    assert result["document"] == json.loads(F1)
    assert result["raw_output"] == F1


def test_swapped_line_taxes_need_review(tmp_path):
    result = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(F2))
    assert result["decision"] == "needs_review"
    assert {reason["path"] for reason in result["reasons"]} == {"/lines/0/taxes/0/amount", "/lines/1/taxes/0/amount"}
    assert result["document"]["lines"][0]["taxes"][0]["amount"] == "2500"


@pytest.mark.parametrize("data, code", [
    (b"\x89PNG\r\n\x1a\nbroken", "damaged_file"), (b"%PDF-1.7\nbroken", "damaged_file"),
    (b"\xff\xd8\xff", "damaged_file"), (b"plain text", "unsupported_format"), (b"", "file_empty")])
def test_unusable_file_fails(tmp_path, data, code):
    path = tmp_path / "page.png"
    path.write_bytes(data)
    result = extract_invoice(path, ReplayReader(F1))
    assert (result["decision"], result["failure"]["stage"], result["failure"]["code"]) == ("failed", "input", code)
    assert result["document"] is None and result["raw_output"] is None


def test_truncated_image_fails(tmp_path):
    buffer = io.BytesIO()
    Image.effect_noise((200, 200), 60).save(buffer, "PNG")
    path = tmp_path / "page.png"
    path.write_bytes(buffer.getvalue()[:2000])
    assert extract_invoice(path, ReplayReader(F1))["failure"]["code"] == "damaged_file"


@pytest.mark.parametrize("limits, image_format, code", [
    (InputLimits(max_bytes=10), "PNG", "file_too_large"), (InputLimits(max_pixels=100), "PNG", "too_many_pixels"),
    (InputLimits(max_pixels=100), "PDF", "too_many_pixels"), (InputLimits(max_pages=1), "PDF", "too_many_pages")])
def test_limits_are_enforced(tmp_path, limits, image_format, code):
    path = save_image(tmp_path / "page", image_format, pages=2 if image_format == "PDF" else 1)
    assert extract_invoice(path, ReplayReader(F1), limits=limits)["failure"]["code"] == code


def test_cut_answer_is_never_accepted(tmp_path):
    path = save_image(tmp_path / "page.png")
    complete = extract_invoice(path, ReplayReader(F1, is_cut=True))
    assert (complete["decision"], complete["reasons"]) == ("needs_review", [{"code": "answer_cut"}])
    partial = extract_invoice(path, ReplayReader(F1[:len(F1) // 2], is_cut=True))
    assert (partial["decision"], partial["failure"]["code"], partial["document"]) == ("failed", "answer_cut", None)


def test_two_page_pdf_reaches_the_reader(tmp_path):
    reader = RecordingReader(F1)
    result = extract_invoice(save_image(tmp_path / "two.pdf", "PDF", pages=2), reader)
    assert len(reader.page_sizes) == 2
    assert (result["decision"], result["metadata"]["page_count"]) == ("accepted", 2)


def test_value_lost_in_normalization_needs_review(tmp_path):
    answer = json.loads(F1)
    answer["header"]["due_date"] = "next month"
    result = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(json.dumps(answer)))
    assert result["reasons"] == [{"code": "value_not_normalized", "path": "/header/due_date"}]


def test_tolerance_is_configurable(tmp_path):
    answer = json.loads(F1)
    answer["totals"]["grand_total"] = "171501"
    path = save_image(tmp_path / "page.png")
    reader = ReplayReader(json.dumps(answer))
    assert extract_invoice(path, reader)["decision"] == "accepted"
    assert extract_invoice(path, reader, tolerance=0)["decision"] == "needs_review"


def test_result_is_deterministic_apart_from_seconds(tmp_path):
    path = save_image(tmp_path / "page.png")
    first, second = (extract_invoice(path, ReplayReader(F1)) for _ in range(2))
    first["metadata"].pop("seconds"), second["metadata"].pop("seconds")
    assert first == second


def test_command_writes_result_and_protects_input(tmp_path):
    path = save_image(tmp_path / "page.png")
    answer, output = tmp_path / "answer.txt", tmp_path / "result.json"
    answer.write_text(F2, encoding="utf-8")
    assert run_engine_command([str(path), "--output", str(output), "--replay", str(answer)]) == 3
    assert json.loads(output.read_text(encoding="utf-8"))["decision"] == "needs_review"
    with pytest.raises(SystemExit):
        run_engine_command([str(path), "--output", str(path), "--replay", str(answer)])


def test_standard_answer_gives_the_same_document_and_its_country(tmp_path):
    """A model trained on the standard invoice is asked for it and its answer is translated."""
    standard = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(F1))
    answer = build_public_result(standard)["invoice"] | {"country": "CO"}

    class StandardReader(ReplayReader):
        is_standard = True

        def read_pages(self, images, prompt):
            self.prompt = prompt
            return super().read_pages(images, prompt)

    reader = StandardReader(json.dumps(answer))
    result = extract_invoice(tmp_path / "page.png", reader)
    assert "country is a two letter code" in reader.prompt
    assert (result["decision"], result["document"]) == ("accepted", standard["document"])
    assert result["metadata"]["country"] == "CO"


@pytest.mark.parametrize("guess", ["ES", "COP", None])
def test_printed_currency_corrects_the_guessed_country(tmp_path, guess):
    """An invoice in Colombian pesos is from Colombia, whatever country the model wrote."""
    standard = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(F1))
    answer = build_public_result(standard)["invoice"] | {"country": guess, "currency": "COP"}

    class StandardReader(ReplayReader):
        is_standard = True

    result = extract_invoice(tmp_path / "page.png", StandardReader(json.dumps(answer)))
    assert result["metadata"]["country"] == "CO"


def test_long_invoice_keeps_the_reading_that_adds_up(tmp_path):
    """The whole reading lost the line of the second page, and the pages together have both."""
    single = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(F1))
    complete = build_public_result(single)["invoice"]
    blank_totals = dict.fromkeys(complete["totals"])
    answers = {2: {**complete, "lines": complete["lines"][:1]}}
    first, second = ({**complete, "lines": complete["lines"][:1], "taxes": [], "totals": blank_totals},
                     {**complete, "issuer": None, "number": None, "lines": complete["lines"][1:]})

    class PagedReader(ReplayReader):
        is_standard = True
        alone = iter((first, second))

        def read_pages(self, images, prompt):
            return Reading(json.dumps(answers[2] if len(images) == 2 else next(self.alone)), False)

    result = extract_invoice(save_image(tmp_path / "long.pdf", "PDF", pages=2), PagedReader("{}"))
    assert (result["decision"], result["document"]) == ("accepted", single["document"])


@pytest.mark.parametrize("issuer", [{"name": "Dirección de Impuestos y Aduanas Nacionales", "tax_id": "999999999"},
                                    {"name": "Proveedor Ejemplo", "tax_id": "800.197.268-4"}])
def test_the_tax_office_is_never_accepted_as_the_issuer(tmp_path, issuer):
    result = extract_invoice(save_image(tmp_path / "page.png"), ReplayReader(json.dumps(json.loads(F1) | {"issuer": issuer})))
    assert result["decision"] == "needs_review"
    assert {"code": "issuer_is_tax_authority", "path": "/issuer/tax_id"} in result["reasons"]


@pytest.mark.parametrize("name", ["Asesores de Aduanas del Norte", "Diana Moda", "SAT Repuestos", None])
def test_similar_company_names_are_not_the_tax_office(name):
    assert not is_tax_authority({"name": name, "tax_id": "999999999"})
