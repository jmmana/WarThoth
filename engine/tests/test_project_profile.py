import copy
import json

import pytest
from build_invented_xml import build_invented_xml

from warthoth_engine.extract_invoice import extract_invoice
from warthoth_engine.project_profile import PROFILES, project_profile
from warthoth_engine.run_engine_command import run_engine_command


@pytest.fixture
def result(tmp_path):
    path = tmp_path / "a.xml"
    path.write_bytes(build_invented_xml())
    return extract_invoice(path, None)


@pytest.mark.parametrize("name", PROFILES)
def test_views_are_versioned_and_never_change_the_result(result, name):
    before = copy.deepcopy(result)
    view = project_profile(result, name)
    assert view["profile"] == {"name": name, "version": "0.1"} and result == before
    for path in view["unfilled"]:
        value = view["data"]
        for part in path.strip("/").split("/"):
            value = value[int(part)] if isinstance(value, list) else value[part]
        assert value in (None, [])


def test_missing_values_stay_null(result):
    view = project_profile(result, "co-dian")
    assert view["data"]["cufe"] is None and view["unfilled"]["/cufe"] == "absent"
    assert view["data"]["emisor"]["digito_verificacion"] is None
    assert view["unfilled"]["/autorizacion/numero"] == "not_supported"
    assert view["data"]["impuestos"]["iva"] == [{"tarifa": "19", "base": "100000.00", "valor": "19000.00"}]
    assert project_profile(result, "accounting")["unfilled"]["/accounts"] == "not_supported"


def test_check_digit_is_split_only_when_written(result):
    result["document"]["issuer"]["tax_id"] = "999999999-9"
    issuer = project_profile(result, "co-dian")["data"]["emisor"]
    assert (issuer["nit"], issuer["digito_verificacion"]) == ("999999999", "9")


def test_command_writes_the_view(tmp_path):
    source, output = tmp_path / "a.xml", tmp_path / "view.json"
    source.write_bytes(build_invented_xml())
    assert run_engine_command([str(source), "--output", str(output), "--profile", "accounting"]) == 0
    assert json.loads(output.read_text())["profile"]["name"] == "accounting"
    folder = tmp_path / "in"
    folder.mkdir()
    (folder / "a.xml").write_bytes(build_invented_xml())
    run_engine_command(["folder", str(folder), str(tmp_path / "out"), "--settle-seconds", "0",
                        "--profile", "co-dian"])
    assert json.loads((tmp_path / "out" / "a.xml.co-dian.json").read_text())["decision"] == "accepted"
