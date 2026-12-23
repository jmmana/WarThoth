"""Model manager on invented adapters inside a temporary root."""

import json

import pytest
from warthoth_engine.engine_error import EngineError
from warthoth_engine.models import find_active_model
from warthoth_engine.models.activate_model import activate_model
from warthoth_engine.models.install_model import install_model
from warthoth_engine.models.list_models import list_models
from warthoth_engine.models.rollback_model import rollback_model
from warthoth_engine.models.run_models_command import run_models_command
from warthoth_engine.models.verify_model import verify_model

_REPOSITORY = "zai-org/GLM-OCR"


def _build_adapter(folder, weights=b"\0", repository=_REPOSITORY):
    """Write a tiny invented adapter with a valid safetensors layout."""
    folder.mkdir()
    header = b'{"invented":{"dtype":"U8","shape":[1],"data_offsets":[0,1]}}'
    (folder / "adapter_model.safetensors").write_bytes(len(header).to_bytes(8, "little") + header + weights)
    (folder / "adapter_config.json").write_text(json.dumps({"base_model_name_or_path": repository}))
    return folder


def _expect_code(code, function, *arguments):
    """Check that the call is refused with this code."""
    with pytest.raises(EngineError) as caught:
        function(*arguments)
    assert caught.value.code == code


def test_install_activate_rollback(tmp_path):
    root = tmp_path / "root"
    assert find_active_model(root) is None
    for version, weights in (("0.1.0", b"a"), ("0.2.0", b"b")):
        install_model(root, _build_adapter(tmp_path / version, weights), "invented", version, "glm-ocr")
    assert list_models(root) == [("invented", "0.1.0"), ("invented", "0.2.0")]
    activate_model(root, "invented", "0.1.0")
    _expect_code("no_previous_model", rollback_model, root)
    activate_model(root, "invented", "0.2.0")
    activate_model(root, "invented", "0.2.0")
    assert find_active_model(root) == ("glm-ocr", root / "invented" / "0.2.0")
    rollback_model(root)
    assert find_active_model(root) == ("glm-ocr", root / "invented" / "0.1.0")
    _expect_code("already_installed", install_model, root, tmp_path / "0.1.0", "invented", "0.1.0", "glm-ocr")


@pytest.mark.parametrize("damage, code", [
    (lambda folder: (folder / "optimizer.pt").write_bytes(b"x"), "pickle_refused"),
    (lambda folder: (folder / "link").symlink_to(folder / "adapter_config.json"), "symlink_refused"),
    (lambda folder: (folder / "adapter_model.safetensors").write_bytes(b"\x80\x04 pickle"), "invalid_weights"),
    (lambda folder: (folder / "adapter_config.json").write_text("{}"), "base_mismatch"),
    (lambda folder: (folder / "adapter_config.json").write_text("[]"), "invalid_adapter"),
    (lambda folder: (folder / "training-config.json").write_text('{"revision": "other"}'), "base_mismatch"),
    (lambda folder: (folder / "adapter_config.json").unlink(), "invalid_adapter"),
])
def test_refused_folders_leave_nothing_installed(tmp_path, damage, code):
    folder = _build_adapter(tmp_path / "adapter")
    damage(folder)
    _expect_code(code, install_model, tmp_path / "root", folder, "invented", "0.1.0", "glm-ocr")
    assert not list((tmp_path / "root").rglob("*.*"))


def test_path_traversal_refused(tmp_path):
    folder = _build_adapter(tmp_path / "adapter")
    _expect_code("invalid_model_id", install_model, tmp_path / "root", folder, "..", "0.1.0", "glm-ocr")


@pytest.mark.parametrize("file", ["adapter_model.safetensors", "manifest.json", "extra.py"])
def test_altered_installation_is_rejected(tmp_path, file):
    root = tmp_path / "root"
    install_model(root, _build_adapter(tmp_path / "adapter"), "invented", "0.1.0", "glm-ocr")
    activate_model(root, "invented", "0.1.0")
    with (root / "invented" / "0.1.0" / file).open("ab") as target:
        target.write(b" ")
    _expect_code("verification_failed", find_active_model, root)
    if file != "manifest.json":
        _expect_code("verification_failed", verify_model, root, "invented", "0.1.0")


def test_command_line_uses_environment_root(tmp_path, monkeypatch, capsys):
    monkeypatch.setenv("WARTHOTH_MODELS_DIR", str(tmp_path / "root"))
    folder = _build_adapter(tmp_path / "adapter")
    assert run_models_command(["install", str(folder), "--name", "invented", "--version", "1",
                               "--base", "glm-ocr"]) == 0
    assert run_models_command(["activate", "invented", "1"]) == 0
    assert run_models_command(["current"]) == 0
    assert run_models_command(["verify", "invented", "2"]) == 1
    output = capsys.readouterr()
    assert "invented 1" in output.out and "not_installed" in output.err
