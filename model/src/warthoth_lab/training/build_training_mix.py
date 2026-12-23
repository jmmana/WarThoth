"""One training folder made from several converted datasets."""

import json
import random
import shutil
from collections import Counter
from pathlib import Path


def _load_rows(manifest: Path) -> list[dict]:
    """Load the rows of a manifest with the folder their images are in."""
    return [{**json.loads(line), "folder": manifest.parent}
            for line in manifest.read_text(encoding="utf-8").splitlines() if line.strip()]


def build_training_mix(recipe: list[dict], output: Path, seed: int = 7) -> dict[str, dict]:
    """Copy the chosen training and validation documents of each source and return the count of each one.

    A recipe entry has name, manifest, train, validation, has_lines and the country of rows without one; counts
    are maximums. Documents reserved for test, and training documents of a company that also appears in test or
    validation, are never copied.
    """
    sources = [(entry, _load_rows(Path(entry["manifest"]).expanduser())) for entry in recipe]
    companies = {split: {row["groups"]["issuer"].casefold() for _, rows in sources for row in rows
                         if row["split"] == split} for split in ("validation", "test")}
    (output / "images").mkdir(parents=True)
    counts, seen, written = {}, set(), []
    for entry, rows in sources:
        count = Counter()
        random.Random(f"{seed}:{entry['name']}").shuffle(rows)
        for row in rows:
            split, company = row["split"], row["groups"]["issuer"].casefold()
            if split == "test" or count[split] >= entry.get(split, 0):
                continue
            if entry.get("has_lines") and not row["reference"]["lines"]:
                continue
            if company in companies["test"] or (split == "train" and company in companies["validation"]):
                count["shared_company"] += 1
                continue
            if row["id"] in seen:
                raise ValueError(f"repeated id {row['id']}")
            seen.add(row["id"])
            folder = row.pop("folder")
            if entry.get("country"):
                row.setdefault("country", entry["country"])
            for name in row["images"]:
                shutil.copyfile(folder / name, output / "images" / Path(name).name)
            row["images"] = [f"images/{Path(name).name}" for name in row["images"]]
            written.append({**row, "source": entry["name"]})
            count[split] += 1
        counts[entry["name"]] = dict(count)
    # A run may stop early or validate only the first rows, so every source is spread over the whole file.
    random.Random(seed).shuffle(written)
    (output / "manifest.jsonl").write_text("".join(json.dumps(row, ensure_ascii=False) + "\n" for row in written),
                                           encoding="utf-8")
    return counts
