"""Learning rate schedule."""

import math


def compute_learning_rate(progress: float, peak: float, warmup: float = 0.03) -> float:
    """Return a linear warmup followed by a cosine decay to a tenth of the peak."""
    if progress < warmup:
        return peak * max(progress, 1e-3) / warmup
    remaining = min(1.0, (progress - warmup) / (1 - warmup))
    return peak * (0.1 + 0.45 * (1 + math.cos(math.pi * remaining)))
