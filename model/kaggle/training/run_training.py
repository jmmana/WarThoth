"""Kaggle entry point: fine-tune one base on fictional invoices and evaluate it on unseen layouts."""

import os
import shutil
import subprocess
import sys
from pathlib import Path

MODEL = "glm-ocr"
TRAINING_OPTIONS = ["--limit", "32", "--longest-first", "--accumulation", "2", "--epochs", "1",
                    "--time-limit", "900"]
VALIDATION_LIMIT = 4


def run_training() -> None:
    """Train on every GPU, then predict the validation split with one process per GPU."""
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==5.25.0", "peft==0.22.0"], check=True)
    manifest = next(Path("/kaggle/input").rglob("manifest.jsonl"))
    # Kaggle may drop the top folder of an uploaded package, so it is copied under its own name.
    source = next(Path("/kaggle/input").rglob("inference/run_model_predictions.py")).parent.parent
    package = Path("/tmp/package")
    shutil.copytree(source, package / "warthoth_lab")
    output = Path("/kaggle/working")
    environment = os.environ | {"PYTHONPATH": str(package), "TOKENIZERS_PARALLELISM": "false",
                                "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    gpu_count = int(subprocess.run([sys.executable, "-c", "import torch; print(torch.cuda.device_count())"],
                                   capture_output=True, text=True, check=True).stdout.split()[-1])
    subprocess.run([sys.executable, "-m", "torch.distributed.run", "--standalone", f"--nproc_per_node={gpu_count}",
                    "-m", "warthoth_lab.training", MODEL, str(manifest), str(output), *TRAINING_OPTIONS],
                   env=environment, check=True)
    running = [subprocess.Popen(
        [sys.executable, "-m", "warthoth_lab.inference", "predict", MODEL, str(manifest), str(output),
         "--adapter", str(output / "adapter"), "--split", "validation", "--limit", str(VALIDATION_LIMIT),
         "--tasks", "extract", "--shard", str(gpu), str(gpu_count)],
        env=environment | {"CUDA_VISIBLE_DEVICES": str(gpu)}) for gpu in range(gpu_count)]
    if any([process.wait() for process in running]):
        raise SystemExit("A prediction process failed; the adapter is saved.")


run_training()
