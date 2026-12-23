"""Following of a running Kaggle notebook."""

import datetime
import os
import subprocess
from pathlib import Path

from .build_progress_summary import build_progress_summary
from .render_progress_page import render_progress_page


def follow_kaggle_training(kernel: str, page: Path, title: str) -> None:
    """Read the live log of a notebook and rewrite the page with every new line until the notebook ends."""
    page.parent.mkdir(parents=True, exist_ok=True)
    text = ""
    command = ["kaggle", "kernels", "logs", "--follow", kernel]
    with subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True, encoding="utf-8",
                          errors="replace", env=os.environ | {"PYTHONIOENCODING": "utf-8"}) as process:
        for line in process.stdout:
            # Only the JSON lines matter; download bars would grow without end.
            if "{" not in line:
                continue
            text += line if line.endswith("\n") else line + "\n"
            summary = build_progress_summary(text)
            draft = page.with_suffix(".tmp")
            draft.write_text(render_progress_page(title, summary, f"{datetime.datetime.now():%H:%M}"),
                             encoding="utf-8")
            draft.replace(page)
