"""State of a training computed from the lines it prints."""

import json

_RECENT = 5


def _parse_lines(text: str) -> list[dict]:
    """Parse the lines that hold a JSON object and skip the rest."""
    entries = []
    for line in text.splitlines():
        start = line.find("{")
        try:
            entry = json.loads(line[start:]) if start >= 0 else None
        except ValueError:
            continue
        if isinstance(entry, dict):
            entries.append(entry)
    return entries


def build_progress_summary(text: str) -> dict:
    """Summarize the phase, the share done, the time left and the learning curves."""
    entries = _parse_lines(text)
    settings = next((entry for entry in entries if "steps" in entry and "rows" in entry), None)
    steps = [entry for entry in entries if "step" in entry and "loss" in entry]
    exams = [entry for entry in entries if "validation_loss" in entry]
    readings = [entry for entry in entries if entry.get("phase") == "prediction"]
    summary = {"phase": "starting", "step": 0, "steps": settings["steps"] if settings else None, "share": 0.0,
               "seconds_left": None, "losses": [(entry["step"], entry["loss"]) for entry in steps],
               "exams": [(entry["step"], entry["validation_loss"]) for entry in exams], "read": None}
    if not settings or not steps:
        return summary
    last = steps[-1]
    summary.update(phase="training", step=last["step"])
    # The run ends with its steps or with its time limit, whichever comes first.
    pace = last["seconds"] / last["step"]
    left = min((settings["steps"] - last["step"]) * pace, settings["time_limit"] - last["seconds"])
    summary["seconds_left"] = max(0, round(left))
    summary["share"] = round(last["seconds"] / (last["seconds"] + max(left, 0)), 3)
    summary["recent_loss"] = round(sum(entry["loss"] for entry in steps[-_RECENT:]) / len(steps[-_RECENT:]), 4)
    if readings or settings["steps"] - last["step"] < 10:
        latest = {entry["shard"]: entry for entry in readings}
        summary.update(phase="reading", share=1.0, seconds_left=None)
        if latest:
            summary["read"] = (sum(entry["done"] for entry in latest.values()),
                               sum(entry["total"] for entry in latest.values()))
    return summary
