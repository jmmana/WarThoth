import csv
import json

from build_invented_xml import build_invented_xml
from PIL import Image

from warthoth_engine.replay_reader import ReplayReader
from warthoth_engine.run_engine_command import run_engine_command


def run(*arguments) -> int:
    return run_engine_command(["folder", *map(str, arguments), "--settle-seconds", "0"])


def names(folder) -> list[str]:
    return sorted(path.relative_to(folder).as_posix() for path in folder.rglob("*") if path.is_file())


def test_originals_move_without_overwriting_and_duplicates_are_found(tmp_path):
    source, target, processed, errors = (tmp_path / name for name in ("in", "out", "done", "bad"))
    source.mkdir()
    processed.mkdir()
    (processed / "a.xml").write_bytes(b"older")
    valid = build_invented_xml()
    (source / "a.xml").write_bytes(valid)
    (source / "b.xml").write_bytes(valid)
    (source / "empty.xml").write_bytes(b"")
    options = (source, target, "--processed", processed, "--errors", errors)
    assert run(*options) == 1
    assert names(source) == []
    assert names(processed) == ["a-2.xml", "a.xml", "b.xml"] and (processed / "a.xml").read_bytes() == b"older"
    assert names(errors) == ["empty.xml"]
    report = json.loads((target / "batch-report.json").read_text())
    assert report["counts"] == {"accepted": 1, "needs_review": 0, "failed": 1, "skipped": 0, "duplicate": 1}
    assert report["files"][1]["duplicate_of"] == "a.xml.json"
    with (target / "batch-report.csv").open(newline="") as stream:
        assert [row["decision"] for row in csv.DictReader(stream)] == ["accepted", "duplicate", "failed"]
    # A new document under an old name keeps the earlier result; the same content is skipped.
    first = (target / "a.xml.json").read_bytes()
    (source / "a.xml").write_bytes(build_invented_xml(payable="1.00"))
    assert run(*options) == 3
    assert (target / "a.xml.json").read_bytes() == first and (target / "a.xml-2.json").is_file()
    (source / "c.xml").write_bytes(valid)
    assert run(*options) == 0
    assert "c.xml" in names(processed) and not (target / "c.xml.json").exists()


def test_model_faults_are_retried_a_bounded_number_of_times(tmp_path, monkeypatch):
    calls = []

    def fail(self, images, prompt):
        calls.append(1)
        raise RuntimeError("invented")

    monkeypatch.setattr(ReplayReader, "read_pages", fail)
    monkeypatch.setattr("time.sleep", lambda seconds: None)
    source, target, errors = tmp_path / "in", tmp_path / "out", tmp_path / "bad"
    source.mkdir()
    Image.new("RGB", (50, 50), "white").save(source / "a.png")
    answer = tmp_path / "answer.json"
    answer.write_text("{}")
    assert run(source, target, "--errors", errors, "--maximum-attempts", "3", "--replay", answer) == 1
    assert len(calls) == 3 and names(errors) == ["a.png"]
    assert json.loads((target / "batch-report.json").read_text())["files"][0]["attempts"] == 3


def test_missing_model_leaves_the_file_in_the_input(tmp_path):
    source, errors = tmp_path / "in", tmp_path / "bad"
    source.mkdir()
    Image.new("RGB", (50, 50), "white").save(source / "a.png")
    run(source, tmp_path / "out", "--errors", errors)
    assert names(source) == ["a.png"] and not errors.exists()
