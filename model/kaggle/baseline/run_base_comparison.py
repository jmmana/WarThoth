"""Kaggle entry point: compare untrained base models on fictional invoices only."""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

DOCUMENT_LIMIT = 4
MODEL_GROUPS = [["xiaomi-ocr-0", "paddleocr-vl-1.8"], ["glm-ocr"]]


def run_base_comparison() -> None:
    """Install pinned libraries and run one group of models per GPU."""
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "transformers==5.25.0"], check=True)
    manifest = next(Path("/kaggle/input").rglob("manifest.jsonl"))
    # Kaggle may drop the top folder of an uploaded package, so it is copied under its own name.
    source = next(Path("/kaggle/input").rglob("inference/run_model_predictions.py")).parent.parent
    package = Path("/tmp/package")
    shutil.copytree(source, package / "warthoth_lab")
    output = Path("/kaggle/working")
    report = subprocess.run([sys.executable, "-c", "import torch, transformers, json; print(json.dumps({"
                             "'torch': torch.__version__, 'transformers': transformers.__version__, "
                             "'gpus': [torch.cuda.get_device_name(i) for i in range(torch.cuda.device_count())]}))"],
                            capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    print(report, flush=True)
    (output / "environment.json").write_text(report + "\n")
    gpu_count = max(1, len(json.loads(report)["gpus"]))

    running = []
    for position, models in enumerate(MODEL_GROUPS):
        environment = os.environ | {"PYTHONPATH": str(package), "CUDA_VISIBLE_DEVICES": str(position % gpu_count)}
        script = " ; ".join(
            f"{sys.executable} -m warthoth_lab.inference predict {name} '{manifest}' '{output}'"
            f" --limit {DOCUMENT_LIMIT} || echo FAILED {name}" for name in models)
        running.append(subprocess.Popen(script, shell=True, env=environment))
        if gpu_count == 1:
            running[-1].wait()
    for process in running:
        process.wait()
    for path in sorted(output.glob("*.jsonl")):
        print(path.name, sum(1 for _ in path.open()), flush=True)


run_base_comparison()
