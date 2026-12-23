"""Predictions of one candidate model over a fictional document set."""

import json
import time
from pathlib import Path

from ..training.build_training_example import build_training_example
from .build_standard_prompt import build_standard_prompt
from .build_typed_template import build_typed_template
from .disable_grouped_attention import disable_grouped_attention
from .list_model_settings import list_model_settings
from .run_attention_in_float32 import run_attention_in_float32

_TOKEN_LIMITS = {"read": 4096, "extract": 8192}


def run_model_predictions(model_name: str, manifest_path: Path, output_directory: Path, limit: int | None = None,
                          split: str | None = None, adapter: Path | None = None, shard: tuple[int, int] = (0, 1),
                          tasks: tuple[str, ...] = ("read", "extract"), is_standard: bool = False,
                          is_complete: bool = False, time_limit: float | None = None) -> None:
    """Run the tasks of a model, optionally with a trained adapter, and save raw outputs per document.

    With is_complete every field is asked for, annotated or not, and the country is never given away.
    The time limit, in seconds, is shared by all the tasks and stops between documents.
    """
    import torch
    from PIL import Image
    from transformers import AutoModelForImageTextToText, AutoProcessor

    deadline = time.monotonic() + time_limit if time_limit else None
    disable_grouped_attention()
    settings = list_model_settings()[model_name]
    if settings.get("dtype") == "bfloat16":
        run_attention_in_float32()
    source = {"pretrained_model_name_or_path": settings["repository"], "revision": settings["revision"]}
    processor = AutoProcessor.from_pretrained(**source)
    # Full precision: the T4 has no native bfloat16 and half precision is not verified for all three.
    model = AutoModelForImageTextToText.from_pretrained(**source, dtype=getattr(torch, settings.get("dtype", "float32")))
    if adapter:
        from peft import PeftModel
        model = PeftModel.from_pretrained(model, adapter).merge_and_unload()
    model = model.to("cuda").eval()

    template_options = {}
    if settings["max_pixels"]:
        size = {"shortest_edge": processor.image_processor.size["shortest_edge"],
                "longest_edge": settings["max_pixels"]}
        template_options["processor_kwargs"] = {"images_kwargs": {"size": size}}
    is_typed = settings.get("is_typed", False)
    if is_typed:
        template_options |= {"template": json.dumps(build_typed_template(), indent=1), "enable_thinking": False}

    available = [task for task, key in (("read", "read_prompt"), ("extract", "extract_lead"))
                 if settings[key] is not None]

    rows = [json.loads(line) for line in manifest_path.read_text(encoding="utf-8").splitlines()]
    rows = [row for row in rows if split in (None, row["split"])][:limit][shard[0]::shard[1]]
    label = f"{model_name}-tuned" if adapter else model_name
    for task in (name for name in available if name in tasks):
        with (output_directory / f"{label}-{task}-{shard[0]}.jsonl").open("w", encoding="utf-8") as output:
            for done, row in enumerate(rows, 1):
                if deadline and time.monotonic() > deadline:
                    print(f"TIME LIMIT {label} {task}: {done - 1} of {len(rows)}", flush=True)
                    break
                result = {"id": row["id"], "output": None}
                if task == "read":
                    prompt = settings["read_prompt"]
                elif is_complete:
                    prompt = build_standard_prompt(settings["extract_lead"])
                else:
                    prompt = build_training_example(row, settings["extract_lead"], is_standard)[0]
                torch.cuda.reset_peak_memory_stats()
                started = time.perf_counter()
                try:
                    images = [Image.open(manifest_path.parent / name).convert("RGB") for name in row["images"]]
                    content = [{"type": "image", "image": image} for image in images]
                    # A typed model takes its template as an option, not as text.
                    texts = [] if is_typed else [{"type": "text", "text": prompt}]
                    messages = [{"role": "user", "content": [*content, *texts]}]
                    inputs = processor.apply_chat_template(
                        messages, tokenize=True, add_generation_prompt=True, return_dict=True,
                        return_tensors="pt", **template_options).to("cuda")
                    with torch.inference_mode():
                        # PaddleOCR-VL ships with the cache off, which made long pages take over 40 minutes.
                        tokens = model.generate(**inputs, max_new_tokens=_TOKEN_LIMITS[task], do_sample=False,
                                                use_cache=True)
                    new_tokens = tokens[0, inputs["input_ids"].shape[1]:]
                    result["output"] = processor.decode(new_tokens, skip_special_tokens=True)
                    result["input_tokens"] = int(inputs["input_ids"].shape[1])
                    result["output_tokens"] = len(new_tokens)
                    result["is_cut"] = len(new_tokens) >= _TOKEN_LIMITS[task]
                except Exception as error:  # One bad document must not lose the rest of the run.
                    result["error"] = f"{type(error).__name__}: {error}"[:500]
                    torch.cuda.empty_cache()
                result["seconds"] = round(time.perf_counter() - started, 3)
                result["peak_gpu_gb"] = round(torch.cuda.max_memory_allocated() / 1e9, 2)
                output.write(json.dumps(result, ensure_ascii=False) + "\n")
                output.flush()
                print(json.dumps({"phase": "prediction", "task": task, "shard": shard[0], "done": done,
                                  "total": len(rows)}), flush=True)
