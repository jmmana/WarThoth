"""Latency statistics over the cases that report seconds."""

import math
from statistics import median


def compute_latency_summary(seconds: list[float]) -> dict:
    """Compute median and nearest-rank p95; null when there are no measurements."""
    if not seconds:
        return {"count": 0, "median_seconds": None, "p95_seconds": None}
    ordered = sorted(float(second) for second in seconds)
    return {"count": len(ordered), "median_seconds": median(ordered),
            "p95_seconds": ordered[math.ceil(len(ordered) * 95 / 100) - 1]}
