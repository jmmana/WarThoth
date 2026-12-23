"""LoRA fine-tuning loop for one or two GPUs."""

import json
import os
import random
import time
from pathlib import Path

from ..inference.disable_grouped_attention import disable_grouped_attention
from ..inference.list_model_settings import list_model_settings
from .build_training_example import build_training_example
from .build_training_inputs import build_training_inputs
from .compute_answer_loss import compute_answer_loss
from .compute_learning_rate import compute_learning_rate
from .compute_validation_loss import compute_validation_loss


def train_invoice_adapter(model_name: str, manifest_path: Path, output: Path, options: dict) -> None:
    """Train an adapter until the epochs or the time limit end, saving it and a log on the way."""
    import torch
    from peft import LoraConfig, get_peft_model, set_peft_model_state_dict
    from PIL import Image
    from safetensors.torch import load_file
    from transformers import AutoModelForImageTextToText, AutoProcessor

    rank, world = int(os.environ.get("RANK", 0)), int(os.environ.get("WORLD_SIZE", 1))
    device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    if device == "cuda":
        device = f"cuda:{int(os.environ.get('LOCAL_RANK', 0))}"
        torch.cuda.set_device(device)
    if world > 1:
        torch.distributed.init_process_group("nccl")
    torch.manual_seed(options["seed"])

    disable_grouped_attention()
    settings = list_model_settings()[model_name]
    source = {"pretrained_model_name_or_path": settings["repository"], "revision": settings["revision"]}
    processor = AutoProcessor.from_pretrained(**source)
    # The frozen base fits in half precision; the adapter itself is kept in full precision by peft.
    model = AutoModelForImageTextToText.from_pretrained(
        **source, dtype=torch.float16 if device.startswith("cuda") else torch.float32)
    end_token = model.generation_config.eos_token_id or processor.tokenizer.eos_token_id
    end_token = end_token[-1] if isinstance(end_token, list) else end_token
    model.config.use_cache = False
    model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
    model = get_peft_model(model, LoraConfig(r=options["rank"], lora_alpha=options["rank"] * 2, lora_dropout=0.05,
                                             target_modules="all-linear", task_type="CAUSAL_LM")).to(device)
    trainable = [parameter for parameter in model.parameters() if parameter.requires_grad]
    optimizer = torch.optim.AdamW(trainable, lr=options["learning_rate"], weight_decay=0.01)
    is_cuda = device.startswith("cuda")
    scaler = torch.amp.GradScaler("cuda", enabled=is_cuda)

    first_step, earlier_seconds = 1, 0.0
    if options["resume"]:
        previous = Path(options["resume"])
        state = torch.load(previous / "training-state.pt", map_location="cpu", weights_only=True)
        set_peft_model_state_dict(model, load_file(previous / "adapter" / "adapter_model.safetensors"))
        optimizer.load_state_dict(state["optimizer"])
        scaler.load_state_dict(state["scaler"])
        first_step, earlier_seconds = state["step"] + 1, state["seconds"]

    rows = [json.loads(line) for line in manifest_path.read_text(encoding="utf-8").splitlines()]
    exam = [row for row in rows if row["split"] == "validation"][:options["exam_size"]][rank::world]
    rows = [row for row in rows if row["split"] == "train"]
    if options["longest_first"]:
        rows.sort(key=lambda row: (len(row["images"]), len(build_training_example(
            row, settings["extract_lead"], options["standard"])[1])), reverse=True)
    rows = rows[:options["limit"]]
    order = []
    for epoch in range(options["epochs"]):
        shuffled = list(range(len(rows)))
        random.Random(f"{options['seed']}:{epoch}").shuffle(shuffled)
        order += shuffled
    steps = len(order) // (options["accumulation"] * world)
    if rank == 0:
        output.mkdir(parents=True, exist_ok=True)
        total = sum(parameter.numel() for parameter in model.parameters())
        summary = {"model": model_name, **source, **options, "rows": len(rows), "steps": steps, "world": world,
                   "trainable_parameters": sum(parameter.numel() for parameter in trainable),
                   "total_parameters_with_adapter": total, "end_token": end_token}
        (output / "training-config.json").write_text(json.dumps(summary, indent=2, default=str) + "\n")
        print(json.dumps(summary, default=str), flush=True)

    def load_inputs(row: dict) -> dict:
        """Load the pages of a row and build its inputs."""
        images = [Image.open(manifest_path.parent / name).convert("RGB") for name in row["images"]]
        prompt, answer = build_training_example(row, settings["extract_lead"], options["standard"])
        return build_training_inputs(processor, images, prompt, answer, end_token)

    def list_exam_inputs():
        """List the inputs of the exam, one at a time, without the documents that are too long."""
        for row in exam:
            inputs = load_inputs(row)
            if inputs["input_ids"].shape[1] <= options["token_limit"]:
                yield inputs

    def save_adapter(step: int) -> None:
        """Save the adapter and what another session needs to go on, from the first process."""
        if rank == 0:
            model.save_pretrained(output / "adapter")
            torch.save({"step": step, "seconds": earlier_seconds + time.monotonic() - started,
                        "optimizer": optimizer.state_dict(), "scaler": scaler.state_dict()},
                       output / "training-state.pt")
            (output / "last-step.txt").write_text(f"{step}\n")

    model.train()
    started = last_saved = time.monotonic()
    skipped, step, longest = 0, first_step - 1, 0
    with open(output / "training-log.jsonl" if rank == 0 else os.devnull, "w", encoding="utf-8") as log:
        for step in range(first_step, steps + 1):
            session_seconds = time.monotonic() - started
            elapsed = earlier_seconds + session_seconds
            # The schedule follows whichever ends first, steps or time, so a cut run still decays.
            progress = max((step - 1) / steps, elapsed / options["time_limit"])
            is_session_over = options["session_limit"] and session_seconds > options["session_limit"]
            is_finished = torch.tensor(float(bool(is_session_over) or elapsed > options["time_limit"]), device=device)
            if world > 1:
                torch.distributed.all_reduce(is_finished)
                shared = torch.tensor(progress, device=device)
                torch.distributed.all_reduce(shared, op=torch.distributed.ReduceOp.MAX)
                progress = float(shared)
            if is_finished > 0:
                step -= 1
                break
            learning_rate = compute_learning_rate(min(progress, 1.0), options["learning_rate"])
            for group in optimizer.param_groups:
                group["lr"] = learning_rate
            first = (step - 1) * options["accumulation"] * world
            batch = order[first:first + options["accumulation"] * world][rank::world]
            total_loss = torch.zeros(2, device=device)
            for index in batch:
                inputs = load_inputs(rows[index])
                if inputs["input_ids"].shape[1] > options["token_limit"]:
                    skipped += 1
                    continue
                longest = max(longest, inputs["input_ids"].shape[1])
                inputs = {name: value.to(device) for name, value in inputs.items()}
                with torch.autocast("cuda", dtype=torch.float16, enabled=is_cuda):
                    loss = compute_answer_loss(model, inputs)
                scaler.scale(loss / options["accumulation"]).backward()
                total_loss += torch.stack([loss.detach().float(), torch.ones((), device=device)])
            # Gradients are averaged by hand because skipped documents would stall a wrapped model.
            if world > 1:
                torch.distributed.all_reduce(total_loss)
                for parameter in trainable:
                    if parameter.grad is None:
                        parameter.grad = torch.zeros_like(parameter)
                    torch.distributed.all_reduce(parameter.grad)
                    parameter.grad /= world
            if total_loss[1] > 0:
                scaler.unscale_(optimizer)
                torch.nn.utils.clip_grad_norm_(trainable, 1.0)
                scaler.step(optimizer)
                scaler.update()
            optimizer.zero_grad(set_to_none=True)
            exam_loss = None
            if options["exam_size"] and (step == 1 or step % options["exam_every"] == 0 or step == steps):
                exam_loss = compute_validation_loss(model, list_exam_inputs(), device, world)
            if rank == 0:
                entry = {"step": step, "loss": round(float(total_loss[0] / total_loss[1].clamp(min=1)), 4),
                         "learning_rate": learning_rate, "skipped": skipped,
                         "longest_tokens": longest,
                         "seconds": round(time.monotonic() - started, 1),
                         "peak_gpu_gb": round(torch.cuda.max_memory_allocated() / 1e9, 2) if is_cuda else None}
                log.write(json.dumps(entry) + "\n")
                log.flush()
                if step % 10 == 0 or step <= 3:
                    print(json.dumps(entry), flush=True)
                if exam_loss is not None:
                    result = json.dumps({"step": step, "validation_loss": exam_loss})
                    log.write(result + "\n")
                    print(result, flush=True)
                if time.monotonic() - last_saved > 900:
                    save_adapter(step)
                    last_saved = time.monotonic()
    save_adapter(step)
    if world > 1:
        torch.distributed.destroy_process_group()
