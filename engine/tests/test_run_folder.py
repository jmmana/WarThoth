import json
import stat
from pathlib import Path

import pytest
from build_invented_xml import build_invented_xml
from PIL import Image

from warthoth_engine.list_stable_files import list_stable_files
from warthoth_engine.replay_reader import ReplayReader
from warthoth_engine.run_engine_command import run_engine_command

F1 = (Path(__file__).parents[2] / "schemas" / "invoice-extraction" / "examples" / "f1-two-rates.json")


def snapshot(folder: Path) -> dict:
    return {path: (path.read_bytes(), path.stat().st_mtime_ns) for path in folder.rglob("*") if path.is_file()}


def run(source: Path, target: Path, *extra: str) -> int:
    return run_engine_command(["folder", str(source), str(target), "--settle-seconds", "0", *extra])


def test_folder_processes_skips_and_keeps_originals(tmp_path, capsys):
    source, target = tmp_path / "in", tmp_path / "out"
    (source / "sub").mkdir(parents=True)
    (source / "a.xml").write_bytes(build_invented_xml())
    (source / "sub" / "a.xml").write_bytes(build_invented_xml(payable="1.00"))
    (source / "broken.pdf").write_bytes(b"%PDF-1.7\nbroken")
    (source / ".hidden").write_bytes(b"x")
    (source / "copy.part").write_bytes(b"x")
    (source / "link.xml").symlink_to(source / "a.xml")
    Image.new("RGB", (100, 100), "white").save(source / "a.png")
    before = snapshot(source)
    replay = ("--replay", str(F1))
    assert run(source, target, *replay) == 1
    assert "accepted: 2, needs_review: 1, failed: 1, skipped: 0" in capsys.readouterr().out
    results = sorted(str(path.relative_to(target)) for path in target.rglob("*") if path.is_file())
    assert results == ["a.png.json", "a.xml.json", "batch-report.csv", "batch-report.json", "broken.pdf.json",
                       "sub/a.xml.json"]
    assert stat.S_IMODE((target / "a.xml.json").stat().st_mode) == 0o600
    assert snapshot(source) == before

    assert run(source, target, *replay) == 0
    assert "skipped: 4" in capsys.readouterr().out
    # New settings reprocess everything; new content reprocesses one file.
    run(source, target, *replay, "--tolerance", "0")
    assert "skipped: 0" in capsys.readouterr().out
    (source / "a.xml").write_bytes(build_invented_xml(payable="2.00"))
    run(source, target, *replay, "--tolerance", "0")
    assert "needs_review: 1, failed: 0, skipped: 3" in capsys.readouterr().out


def test_refused_files_are_not_repeated_but_model_faults_are(tmp_path, capsys):
    source, target = tmp_path / "in", tmp_path / "out"
    source.mkdir()
    (source / "empty.xml").write_bytes(b"")
    Image.new("RGB", (100, 100), "white").save(source / "a.png")
    run(source, target)
    run(source, target)
    assert "failed: 1, skipped: 1" in capsys.readouterr().out.splitlines()[-1]
    assert json.loads((target / "a.png.json").read_text())["failure"]["code"] == "no_reader"


def test_unwritable_result_does_not_stop_the_batch(tmp_path, capsys):
    source, target = tmp_path / "in", tmp_path / "out"
    source.mkdir()
    (target / "a.xml.json").mkdir(parents=True)
    for name in ("a.xml", "b.xml"):
        (source / name).write_bytes(build_invented_xml())
    assert run(source, target) == 1
    assert "accepted: 1, needs_review: 0, failed: 1" in capsys.readouterr().out
    assert not list(target.rglob("*.tmp"))


@pytest.mark.parametrize("output", ["in", "in/out", "."])
def test_nested_folders_are_refused(tmp_path, output):
    (tmp_path / "in").mkdir()
    with pytest.raises(SystemExit):
        run(tmp_path / "in", tmp_path / output)


def test_growing_file_is_not_stable(tmp_path, monkeypatch):
    path = tmp_path / "a"
    path.write_bytes(b"1")
    monkeypatch.setattr("time.sleep", lambda _: path.write_bytes(b"12"))
    assert list_stable_files([path], 1) == ([], [path])


def test_watch_loads_nothing_twice_and_ends_on_interrupt(tmp_path, monkeypatch, capsys):
    source, target = tmp_path / "in", tmp_path / "out"
    source.mkdir()
    (source / "a.xml").write_bytes(build_invented_xml())
    rounds = []

    def pause(seconds):
        if seconds == 1:
            rounds.append(None)
            if len(rounds) == 1:
                (source / "b.xml").write_bytes(build_invented_xml(payable="119000.50"))
            if len(rounds) == 3:
                raise KeyboardInterrupt

    monkeypatch.setattr("time.sleep", pause)
    assert run(source, target, "--watch") == 0
    assert "accepted: 2, needs_review: 0, failed: 0, skipped: 0" in capsys.readouterr().out
