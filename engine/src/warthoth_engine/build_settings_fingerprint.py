"""Fingerprint of everything that can change a result."""

import hashlib
import json


def build_settings_fingerprint(settings: dict) -> str:
    """Build a stable hash of the resolved settings."""
    text = json.dumps(settings, sort_keys=True, ensure_ascii=False, default=str)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
