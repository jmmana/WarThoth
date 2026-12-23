"""Tests of the training progress."""

import json

from warthoth_lab.progress.build_progress_summary import build_progress_summary
from warthoth_lab.progress.render_progress_page import render_progress_page

SETTINGS = {"rows": 40, "steps": 100, "time_limit": 1000}


def write_log(*entries: dict) -> str:
    """Write a log with noise around its JSON lines."""
    return "Downloading 10%\n{broken\n" + "\n".join(json.dumps(entry) for entry in (SETTINGS, *entries))


def test_training_share_and_time_left():
    """Progress follows the steps, or the time limit when it comes first."""
    entry = {"step": 50, "loss": 0.2, "seconds": 300}
    summary = build_progress_summary(write_log(entry))
    assert (summary["phase"], summary["share"], summary["seconds_left"]) == ("training", 0.5, 300)
    assert build_progress_summary(write_log({**entry, "seconds": 900}))["seconds_left"] == 100


def test_phases_before_and_after_training():
    """A log without steps is starting, and the readings of every GPU are added."""
    assert build_progress_summary("")["phase"] == "starting"
    log = write_log({"step": 60, "loss": 0.1, "seconds": 999}, {"step": 60, "validation_loss": 0.3},
                    {"phase": "prediction", "shard": 0, "done": 3, "total": 50},
                    {"phase": "prediction", "shard": 1, "done": 4, "total": 50},
                    {"phase": "prediction", "shard": 0, "done": 5, "total": 50})
    summary = build_progress_summary(log)
    assert summary["phase"] == "reading" and summary["read"] == (9, 100)
    page = render_progress_page("Prueba", summary, "10:00")
    assert "9 de 100" in page and "0.3000" in page
    assert "Preparando" in render_progress_page("Prueba", build_progress_summary(""), "10:00")
