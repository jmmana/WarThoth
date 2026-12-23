"""Reader that returns a saved answer instead of running a model."""

import hashlib

from PIL import Image
from warthoth_lab.inference.list_model_settings import list_model_settings

from .page_reader import Reading


class ReplayReader:
    """Replays one saved answer; it never looks at the pages."""

    model_id = "replay"
    adapter = None
    is_standard = False

    def __init__(self, answer: str, is_cut: bool = False) -> None:
        """Keep the answer; its hash is the revision."""
        self._reading = Reading(answer, is_cut)
        self.revision = hashlib.sha256(answer.encode("utf-8")).hexdigest()
        self.extract_lead = list_model_settings()["xiaomi-ocr-0"]["extract_lead"]
        self.settings = {"is_cut": is_cut}

    def read_pages(self, images: list[Image.Image], prompt: str) -> Reading:
        """Return the saved answer."""
        return self._reading
