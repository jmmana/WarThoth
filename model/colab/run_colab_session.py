"""Colab entry point: train on one GPU, keep a copy in another folder and go on from it after a cut."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import threading
from pathlib import Path

MODEL = "glm-ocr"
# One GPU with 4 documents per step makes the same steps as the two GPUs of Kaggle with 2 each.
TRAINING_OPTIONS = ["--standard", "--accumulation", "4", "--epochs", "1", "--token-limit", "18432",
                    "--time-limit", "64800"]
# Four readers at once ran out of memory on a 24 GB GPU.
READERS = 2
CHECK_SECONDS = 20


def _read_step(path: Path) -> int:
    """Read a step number; a missing or unfinished file counts as zero."""
    try:
        return int(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return 0


def _find_newest_copy(store: Path) -> tuple[Path | None, int]:
    """Return the newest whole copy and its step."""
    step, folder = max((_read_step(store / name / "copied-step.txt"), store / name) for name in ("copy-a", "copy-b"))
    return (folder, step) if step else (None, 0)


def _copy_checkpoint(output: Path, store: Path) -> None:
    """Copy the last checkpoint over the older of the two copies, so a cut always leaves a whole one."""
    step = _read_step(output / "last-step.txt")
    newest, newest_step = _find_newest_copy(store)
    if step <= newest_step:
        return
    target = store / ("copy-b" if newest == store / "copy-a" else "copy-a")
    (target / "adapter").mkdir(parents=True, exist_ok=True)
    # The same names are overwritten because deleted files keep using space in the trash of a mounted Drive.
    (target / "copied-step.txt").write_text("0", encoding="utf-8")
    for source in [*(output / "adapter").iterdir(), output / "training-state.pt"]:
        shutil.copyfile(source, target / source.relative_to(output))
    (target / "copied-step.txt").write_text(str(step), encoding="utf-8")
    print(f"Copia guardada: paso {step}", flush=True)


def _copy_logs(output: Path, store: Path, first_step: int) -> None:
    """Copy the log and the settings of this session under its first step."""
    for name in ("training-log.jsonl", "training-config.json"):
        if (output / name).exists():
            (store / "logs").mkdir(parents=True, exist_ok=True)
            shutil.copyfile(output / name, store / "logs" / f"from-step-{first_step:05d}-{name}")


def _print_estimate(output: Path) -> None:
    """Print how long the remaining steps take at the speed of this session."""
    log = (output / "training-log.jsonl").read_text(encoding="utf-8").splitlines()
    entries = [entry for entry in map(json.loads, log) if "seconds" in entry]
    steps = json.loads((output / "training-config.json").read_text(encoding="utf-8"))["steps"]
    if len(entries) < 2:
        return
    first, last = entries[0], entries[-1]
    speed = (last["seconds"] - first["seconds"]) / (last["step"] - first["step"])
    print(f"Paso {last['step']} de {steps}. {speed:.1f} s por paso. "
          f"Faltan unas {speed * (steps - last['step']) / 3600:.1f} h. Memoria: {last['peak_gpu_gb']} GB", flush=True)


def _read_validation(manifest: Path, adapter: Path, predictions: Path, limit: int | None, environment: dict) -> None:
    """Read the validation documents with several processes and stop if any of them was not read."""
    chosen = ["--limit", str(limit)] if limit else []
    readers = [subprocess.Popen([sys.executable, "-m", "warthoth_lab.inference", "predict", MODEL, str(manifest),
                                 str(predictions), "--adapter", str(adapter), "--split", "validation", *chosen,
                                 "--tasks", "extract", "--standard", "--shard", str(index), str(READERS)],
                                env=environment) for index in range(READERS)]
    codes = [reader.wait() for reader in readers]
    rows = [json.loads(line) for path in predictions.glob("*-extract-*.jsonl")
            for line in path.read_text(encoding="utf-8").splitlines()]
    failed = sum(bool(row.get("error")) for row in rows)
    print(f"Lecturas: {len(rows)}, con error: {failed}", flush=True)
    if any(codes) or failed:
        raise RuntimeError("Hay documentos de validación sin leer.")


def run_colab_session(manifest: Path, store: Path, output: Path, minutes: float | None, limit: int | None) -> None:
    """Train from the newest copy, for some minutes or to the end, and then read the validation split."""
    environment = os.environ | {"PYTHONPATH": str(Path(__file__).resolve().parent.parent / "src"),
                                "TOKENIZERS_PARALLELISM": "false",
                                "PYTORCH_CUDA_ALLOC_CONF": "expandable_segments:True"}
    store.mkdir(parents=True, exist_ok=True)
    shutil.rmtree(output, ignore_errors=True)
    copy, first_step = _find_newest_copy(store)
    resume, extra = [], ["--limit", str(limit)] if limit else []
    if copy:
        print(f"Continúa desde el paso {first_step}", flush=True)
        previous = output.with_name(output.name + "-previous")
        shutil.rmtree(previous, ignore_errors=True)
        shutil.copytree(copy, previous)
        resume = ["--resume", str(previous)]
    if minutes:
        extra += ["--session-limit", str(minutes * 60)]
    is_over = threading.Event()

    def keep_copies() -> None:
        """Copy every new checkpoint while the training runs."""
        while not is_over.wait(CHECK_SECONDS):
            try:
                _copy_checkpoint(output, store)
                _copy_logs(output, store, first_step)
            except OSError as error:
                print(f"No se pudo copiar, se reintenta: {error}", flush=True)

    if not (store / "trained.txt").exists():
        keeper = threading.Thread(target=keep_copies)
        keeper.start()
        try:
            subprocess.run([sys.executable, "-m", "warthoth_lab.training", MODEL, str(manifest), str(output),
                            *TRAINING_OPTIONS, *extra, *resume], env=environment, check=True)
        finally:
            is_over.set()
            keeper.join()
        _copy_checkpoint(output, store)
        _copy_logs(output, store, first_step)
        _print_estimate(output)
        steps = json.loads((output / "training-config.json").read_text(encoding="utf-8"))["steps"]
        if _read_step(output / "last-step.txt") < steps:
            print("Sesión terminada; ejecuta de nuevo sin --minutes para continuar.", flush=True)
            return
        (store / "trained.txt").write_text(f"{steps}\n", encoding="utf-8")
    adapter = _find_newest_copy(store)[0] / "adapter"
    predictions = output.with_name(output.name + "-validation")
    predictions.mkdir(exist_ok=True)
    _read_validation(manifest, adapter, predictions, limit, environment)
    shutil.copytree(predictions, store / "validation", dirs_exist_ok=True)
    print("LISTO: modelo y lecturas de validación guardados.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("store", type=Path, help="folder for the copies")
    parser.add_argument("--output", type=Path, default=Path("/content/training"))
    parser.add_argument("--minutes", type=float, default=None, help="stop after these minutes")
    parser.add_argument("--limit", type=int, default=None, help="few documents, only to try the script")
    run_colab_session(**vars(parser.parse_args()))
