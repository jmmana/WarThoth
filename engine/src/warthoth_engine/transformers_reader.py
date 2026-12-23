"""Reader that runs a pinned base model, optionally with a LoRA adapter, on this machine."""

import hashlib
import json
from pathlib import Path

from PIL import Image
from warthoth_lab.inference.list_model_settings import list_model_settings

from .engine_error import EngineError
from .page_reader import Reading

_ADAPTER_FILES = ("adapter_config.json", "adapter_model.safetensors")


def _build_adapter_identity(directory: Path) -> dict:
    """Identify an adapter by its directory name and the hash of its files."""
    if not all((directory / name).is_file() for name in _ADAPTER_FILES):
        raise EngineError("model", "invalid_adapter", f"The adapter directory needs {', '.join(_ADAPTER_FILES)}.")
    digest = hashlib.sha256()
    for name in _ADAPTER_FILES:
        with (directory / name).open("rb") as source:
            digest.update(hashlib.file_digest(source, "sha256").digest())
    resolved = directory.resolve()
    # An installed model lives in NAME/VERSION.
    name = f"{resolved.parent.name}/{resolved.name}" if (resolved / "manifest.json").is_file() else resolved.name
    return {"name": name, "sha256": digest.hexdigest()}


def _has_standard_answers(directory: Path | None) -> bool:
    """Tell from its manifest whether an installed model answers with the standard invoice."""
    manifest = directory and directory / "manifest.json"
    return bool(manifest and manifest.is_file()
                and json.loads(manifest.read_text(encoding="utf-8")).get("answer_format") == "standard")


class TransformersReader:
    """Loads the model on first use; torch and transformers are imported only then."""

    def __init__(self, model_name: str, adapter_directory: Path | None = None,
                 can_download: bool = False, max_new_tokens: int = 8192) -> None:
        """Resolve the pinned base revision and the adapter identity."""
        base = list_model_settings().get(model_name)
        if not base or not base["extract_lead"]:
            raise EngineError("model", "unsupported_model", "This model has no structured extraction.")
        self.model_id, self.revision = base["repository"], base["revision"]
        self.extract_lead = base["extract_lead"]
        self.adapter = None if adapter_directory is None else _build_adapter_identity(adapter_directory)
        self.is_standard = _has_standard_answers(adapter_directory)
        self.settings = {"max_new_tokens": max_new_tokens}
        self._adapter_directory, self._can_download = adapter_directory, can_download
        self._max_pixels, self._max_new_tokens = base["max_pixels"], max_new_tokens
        self._loaded = None

    def _load_model(self) -> tuple:
        """Load processor and model without remote code."""
        if self._loaded:
            return self._loaded
        try:
            import torch
            from transformers import AutoModelForImageTextToText, AutoProcessor

            source = {"pretrained_model_name_or_path": self.model_id, "revision": self.revision,
                      "trust_remote_code": False, "local_files_only": not self._can_download}
            processor = AutoProcessor.from_pretrained(**source)
            model = AutoModelForImageTextToText.from_pretrained(**source, dtype=torch.float32)
            if self._adapter_directory is not None:
                from peft import PeftModel

                model = PeftModel.from_pretrained(model, str(self._adapter_directory))
            device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
            self._loaded = torch, processor, model.to(device).eval(), device
        except ImportError as error:
            raise EngineError("model", "missing_dependency", "Install the 'transformers' extra.") from error
        except Exception as error:
            raise EngineError("model", "model_not_loaded", type(error).__name__) from error
        return self._loaded

    def read_pages(self, images: list[Image.Image], prompt: str) -> Reading:
        """Generate greedily; an answer that reaches the token limit counts as cut."""
        torch, processor, model, device = self._load_model()
        options = {}
        if self._max_pixels:
            size = {"shortest_edge": processor.image_processor.size["shortest_edge"],
                    "longest_edge": self._max_pixels}
            options["processor_kwargs"] = {"images_kwargs": {"size": size}}
        content = [{"type": "image", "image": image} for image in images]
        messages = [{"role": "user", "content": [*content, {"type": "text", "text": prompt}]}]
        inputs = processor.apply_chat_template(
            messages, tokenize=True, add_generation_prompt=True, return_dict=True,
            return_tensors="pt", **options).to(device)
        with torch.inference_mode():
            tokens = model.generate(**inputs, max_new_tokens=self._max_new_tokens, do_sample=False)
        new_tokens = tokens[0, inputs["input_ids"].shape[1]:]
        return Reading(processor.decode(new_tokens, skip_special_tokens=True),
                       len(new_tokens) >= self._max_new_tokens)
