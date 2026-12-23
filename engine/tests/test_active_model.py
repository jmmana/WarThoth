"""Checks of the --model active option."""

import argparse
import json

import pytest

from warthoth_engine import build_reader_from_options as module
from warthoth_engine.add_reader_arguments import add_reader_arguments


def _parse_options(*arguments: str) -> tuple:
    """Parse reader options like a command does."""
    parser = argparse.ArgumentParser()
    add_reader_arguments(parser)
    return parser, parser.parse_args(arguments)


def test_active_model_gives_base_and_adapter(tmp_path, monkeypatch):
    """The active model is identified by its name and version."""
    directory = tmp_path / "warthoth-invoice" / "0.1.0"
    directory.mkdir(parents=True)
    for name in ("adapter_config.json", "adapter_model.safetensors", "manifest.json"):
        (directory / name).write_text(json.dumps({}))
    monkeypatch.setattr(module, "find_active_model", lambda: ("glm-ocr", directory))
    reader, _ = module.build_reader_from_options(*_parse_options("--model", "active"))
    assert reader.adapter["name"] == "warthoth-invoice/0.1.0"


def test_active_model_must_exist(monkeypatch, capsys):
    """Without an active model the command stops and says how to choose one."""
    monkeypatch.setattr(module, "find_active_model", lambda: None)
    with pytest.raises(SystemExit):
        module.build_reader_from_options(*_parse_options("--model", "active"))
    assert "activate" in capsys.readouterr().err
