"""Command line of the Engine."""

import argparse
import sys
from pathlib import Path

from .add_reader_arguments import add_reader_arguments
from .build_reader_from_options import build_reader_from_options
from .extract_invoice import extract_invoice
from .project_profile import PROFILES, project_profile
from .write_result_file import write_result_file

_EXIT_CODES = {"accepted": 0, "failed": 1, "needs_review": 3}


def run_engine_command(arguments: list[str] | None = None) -> int:
    """Run one file, a folder or the local API; for one file exit 0 accepted, 3 needs review, 1 failed."""
    arguments = sys.argv[1:] if arguments is None else arguments
    if arguments[:1] == ["folder"]:
        from .run_folder_command import run_folder_command

        return run_folder_command(arguments[1:])
    if arguments[:1] == ["serve"]:
        from .run_serve_command import run_serve_command

        return run_serve_command(arguments[1:])
    parser = argparse.ArgumentParser(
        prog="warthoth_engine", description="Extract and verify one invoice locally.",
        epilog="Other commands: 'folder INPUT OUTPUT' and 'serve'. Add -h after them for help.")
    parser.add_argument("file", type=Path, help="PNG, JPEG, PDF, DIAN UBL XML or ZIP invoice")
    parser.add_argument("--output", type=Path, required=True, help="result JSON file")
    parser.add_argument("--profile", choices=PROFILES, help="write this view instead of the full result")
    add_reader_arguments(parser)
    options = parser.parse_args(arguments)
    if options.output.resolve() == options.file.resolve():
        parser.error("--output must not overwrite the input file")
    reader, limits = build_reader_from_options(parser, options)
    result = extract_invoice(options.file, reader, options.tolerance, limits)
    write_result_file(options.output, project_profile(result, options.profile) if options.profile else result)
    print(result["decision"])
    return _EXIT_CODES[result["decision"]]
