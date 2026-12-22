"""Reading of JSON Lines inputs keyed by id."""

import json
from decimal import Decimal
from pathlib import Path


def read_jsonl_rows(path: Path) -> dict[str, dict]:
    """Read rows by id, raising ValueError on bad lines or duplicate ids."""
    rows: dict[str, dict] = {}
    with Path(path).open(encoding="utf-8-sig") as lines:
        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            try:
                row = json.loads(line, parse_float=Decimal)
            except ValueError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON ({error})") from error
            if not isinstance(row, dict) or not isinstance(row.get("id"), str) or not row["id"]:
                raise ValueError(f"{path}:{line_number}: each row needs a text 'id'")
            if row["id"] in rows:
                raise ValueError(f"{path}:{line_number}: duplicate id '{row['id']}'")
            rows[row["id"]] = row
    return rows
