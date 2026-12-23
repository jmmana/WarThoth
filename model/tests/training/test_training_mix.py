"""Tests of the training mix."""

import json

from warthoth_lab.training.build_training_mix import build_training_mix


def test_mix_never_copies_test_companies(tmp_path):
    """Test documents and companies stay out, and limits are respected."""
    recipe = []
    rows = {"a": [("a1", "train", "Uno"), ("a2", "train", "Dos"), ("a3", "test", "Tres"), ("a4", "train", "Cinco")],
            "b": [("b1", "train", "TRES"), ("b2", "validation", "Cuatro"), ("b3", "train", "cuatro")]}
    for name, documents in rows.items():
        folder = tmp_path / name
        (folder / "images").mkdir(parents=True)
        lines = []
        for identifier, split, issuer in documents:
            (folder / f"images/{identifier}.jpg").write_bytes(b"x")
            lines.append(json.dumps({"id": identifier, "images": [f"images/{identifier}.jpg"], "split": split,
                                     "groups": {"issuer": issuer}, "reference": {"lines": [1]}}))
        (folder / "manifest.jsonl").write_text("\n".join(lines))
        recipe.append({"name": name, "manifest": str(folder / "manifest.jsonl"), "train": 2, "validation": 5})
    counts = build_training_mix(recipe, tmp_path / "mix")
    assert counts == {"a": {"train": 2}, "b": {"validation": 1, "shared_company": 2}}
    copied = [json.loads(line) for line in (tmp_path / "mix/manifest.jsonl").read_text().splitlines()]
    assert not {"a3", "b1", "b3"} & {row["id"] for row in copied}
    assert all((tmp_path / "mix" / name).exists() for row in copied for name in row["images"])
