"""Command that serves the local API."""

import argparse
import logging
from pathlib import Path

from .add_reader_arguments import add_reader_arguments
from .build_reader_from_options import build_reader_from_options
from .load_api_token import load_api_token

_HOST = "127.0.0.1"


def run_serve_command(arguments: list[str]) -> int:
    """Serve the API on this machine only, until interrupted."""
    parser = argparse.ArgumentParser(prog="warthoth_engine serve", description=f"Local API on {_HOST} only.")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--token-file", type=Path, default=Path.home() / ".warthoth" / "api-token")
    add_reader_arguments(parser)
    options = parser.parse_args(arguments)
    if not 0 < options.port < 65536:
        parser.error("--port must be between 1 and 65535")
    reader, limits = build_reader_from_options(parser, options)
    try:
        import uvicorn

        from .build_api_app import build_api_app
    except ImportError:
        parser.error("install the 'api' extra")
    try:
        token = load_api_token(options.token_file)
    except (OSError, ValueError) as error:
        parser.error(f"cannot use the token file: {type(error).__name__}")
    logging.basicConfig(format="%(asctime)s %(message)s")
    logging.getLogger("warthoth_engine").setLevel(logging.INFO)
    print(f"Listening on http://{_HOST}:{options.port} ; token file: {options.token_file}", flush=True)
    uvicorn.run(build_api_app(reader, token, options.port, options.tolerance, limits, options.country), host=_HOST,
                port=options.port, access_log=False, log_level="warning", server_header=False,
                proxy_headers=False, ws="none")
    return 0
