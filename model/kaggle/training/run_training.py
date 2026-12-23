"""Kaggle entry point: fine-tune one base in two sessions and read the validation split after the second.

The second session is the same script with the output of the first one attached as a kernel source.
"""

import os
import shutil
import subprocess
import sys
from pathlib import Path

MODEL = "glm-ocr"
TRAINING_OPTIONS = ["--standard", "--accumulation", "2", "--epochs", "1", "--token-limit", "18432",
                    "--time-limit", "64800", "--session-limit", "32400"]
VALIDATION_LIMIT = 100


def run_training() -> None:
    """Train on every GPU; a resumed session also predicts the validation split with one process per GPU."""
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==5.25.0", "peft==0.22.0"], check=True)
    manifest = next(Path("/kaggle/input").rglob("manifest.jsonl"))
    # Kaggle may drop the top folder of an uploaded package, so it is copied under its own name.
    source = next(Path("/kaggle/input").rglob("inference/run_model_predictions.py")).parent.parent
    package = Path("/tmp/package")
    shutil.copytree(source, package / "warthoth_lab")
    output = Path("/kaggle/working")
    state = next(Path("/kaggle/input").rglob("training-state.pt"), None)
    resume = ["--resume", str(state.parent)] if state else []
    environment = os.environ | {"PYTHONPATH": str(package), "TOKENIZERS_PARALLELISM": "false",
                                "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    gpu_count = int(subprocess.run([sys.executable, "-c", "import torch; print(torch.cuda.device_count())"],
                                   capture_output=True, text=True, check=True).stdout.split()[-1])
    subprocess.run([sys.executable, "-m", "torch.distributed.run", "--standalone", f"--nproc_per_node={gpu_count}",
                    "-m", "warthoth_lab.training", MODEL, str(manifest), str(output), *TRAINING_OPTIONS,
                    *resume], env=environment, check=True)
    if not state:
        return
    running = [subprocess.Popen(
        [sys.executable, "-m", "warthoth_lab.inference", "predict", MODEL, str(manifest), str(output),
         "--adapter", str(output / "adapter"), "--split", "validation", "--limit", str(VALIDATION_LIMIT),
         "--tasks", "extract", "--standard", "--shard", str(gpu), str(gpu_count)],
        env=environment | {"CUDA_VISIBLE_DEVICES": str(gpu)}) for gpu in range(gpu_count)]
    if any([process.wait() for process in running]):
        raise SystemExit("A prediction process failed; the adapter is saved.")


run_training()
