"""Command line of the local model manager."""

import argparse
import sys
from pathlib import Path

from ..engine_error import EngineError
from .activate_model import activate_model
from .install_model import install_model
from .list_models import list_models
from .read_active_pointer import read_active_pointer
from .resolve_models_root import resolve_models_root
from .rollback_model import rollback_model
from .verify_model import verify_model
from .verify_pointer_entry import verify_pointer_entry


def run_models_command(arguments: list[str] | None = None) -> int:
    """Run one model manager command; return 0, or 1 on a refused operation."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_engine.models",
                                     description="Local adapters only: nothing is downloaded or published.")
    parser.add_argument("--root", type=Path, help="models folder (default ~/.warthoth/models)")
    commands = parser.add_subparsers(dest="command", required=True)
    install = commands.add_parser("install", help="copy a local adapter folder")
    install.add_argument("folder", type=Path)
    for name in ("--name", "--version", "--base"):
        install.add_argument(name, required=True)
    install.add_argument("--licence", default="not declared")
    install.add_argument("--answer-format", choices=("internal", "standard"), default="internal",
                         help="what the model was trained to write; standard since v0.2")
    for command in ("verify", "activate"):
        chosen = commands.add_parser(command, help=f"{command} an installed version")
        chosen.add_argument("name")
        chosen.add_argument("version")
    for command in ("list", "rollback", "current"):
        commands.add_parser(command)
    options = parser.parse_args(arguments)
    root = resolve_models_root(options.root)
    try:
        if options.command == "install":
            install_model(root, options.folder, options.name, options.version, options.base, options.licence,
                          options.answer_format)
            print(f"installed {options.name} {options.version}")
        elif options.command == "verify":
            verify_model(root, options.name, options.version)
            print(f"verified {options.name} {options.version}")
        elif options.command == "activate":
            activate_model(root, options.name, options.version)
            print(f"active {options.name} {options.version}")
        elif options.command == "rollback":
            entry = rollback_model(root)
            print(f"active {entry['name']} {entry['version']}")
        elif options.command == "current":
            entry = read_active_pointer(root)["active"]
            if entry:
                verify_pointer_entry(root, entry)
            print(f"{entry['name']} {entry['version']}" if entry else "no active model")
        else:
            for name, version in list_models(root):
                print(f"{name} {version}")
    except EngineError as error:
        print(f"{error.code}: {error.message}", file=sys.stderr)
        return 1
    except OSError as error:
        print(f"file_error: {type(error).__name__}", file=sys.stderr)
        return 1
    return 0
