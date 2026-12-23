"""Kaggle entry point: three teachers read the same public and fictional training documents."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

# Prefixes: own generator, Spanish fictional, ReceiptBench, CORD, Portugal and fictional receipts.
SAMPLE = ["syn=16", "es=8", "rb=32", "cord=12", "pt=20", "sr=8"]
# Task and time limit in seconds; together they stay under the weekly quota left by the training.
TEACHERS = [("paddleocr-vl-1.8", "read", 1500), ("nuextract3", "extract", 3600), ("xiaomi-ocr-0", "extract", 2700)]


def run_teachers() -> None:
    """Choose the sample and run each teacher with one process per GPU."""
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==5.25.0"], check=True)
    source = next(Path("/kaggle/input").rglob("manifest.jsonl"))
    # Kaggle may drop the top folder of an uploaded package, so it is copied under its own name.
    code = next(Path("/kaggle/input").rglob("inference/run_model_predictions.py")).parent.parent
    package = Path("/tmp/package")
    shutil.copytree(code, package / "warthoth_lab")
    environment = os.environ | {"PYTHONPATH": str(package), "TOKENIZERS_PARALLELISM": "false",
                                "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    # Image names are relative to the manifest, so the sample sits next to a link to them.
    sample = Path("/tmp/sample")
    sample.mkdir()
    (sample / "images").symlink_to(source.parent / "images")
    manifest, output = sample / "manifest.jsonl", Path("/kaggle/working")
    subprocess.run([sys.executable, "-m", "warthoth_lab.teachers", "sample", str(source), str(manifest), *SAMPLE],
                   env=environment, check=True)
    shutil.copy(manifest, output / "sample.jsonl")
    gpu_count = int(subprocess.run([sys.executable, "-c", "import torch; print(torch.cuda.device_count())"],
                                   capture_output=True, text=True, check=True).stdout.split()[-1])
    for model, task, time_limit in TEACHERS:
        running = [subprocess.Popen(
            [sys.executable, "-m", "warthoth_lab.inference", "predict", model, str(manifest), str(output),
             "--tasks", task, "--complete", "--time-limit", str(time_limit), "--shard", str(gpu), str(gpu_count)],
            env=environment | {"CUDA_VISIBLE_DEVICES": str(gpu)}) for gpu in range(gpu_count)]
        if any([process.wait() for process in running]):
            print(f"FAILED {model}", flush=True)


run_teachers()
