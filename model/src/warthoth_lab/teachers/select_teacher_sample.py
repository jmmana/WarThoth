"""Repeatable choice of the training documents the teachers read."""

import hashlib


def select_teacher_sample(rows: list[dict], sizes: dict[str, int]) -> list[dict]:
    """Return up to the given number of training documents per identifier prefix, in a mixed fixed order."""
    ordered = sorted(rows, key=lambda row: hashlib.sha256(row["id"].encode()).hexdigest())
    left, sample = dict(sizes), []
    for row in ordered:
        source = row["id"].split("-")[0]
        # Validation and test documents never reach a teacher.
        if row["split"] == "train" and left.get(source, 0) > 0:
            left[source] -= 1
            sample.append(row)
    return sample
