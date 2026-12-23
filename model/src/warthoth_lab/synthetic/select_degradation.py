"""Degradation of one document variant."""

import random


def select_degradation(seed: str) -> dict:
    """Pick the degradation name, strength and seed of one variant."""
    generator = random.Random(f"{seed}:degradation")
    name = generator.choices(("clean", "scan", "photo"), weights=(30, 30, 40))[0]
    strength = 0.0 if name == "clean" else round(generator.uniform(0.25, 1.0), 2)
    return {"name": name, "strength": strength, "seed": f"{seed}:pixels"}
