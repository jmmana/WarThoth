"""Command that serves the App."""

import argparse
import logging
import os
from pathlib import Path

from warthoth_engine.add_reader_arguments import add_reader_arguments
from warthoth_engine.build_reader_from_options import build_reader_from_options
from warthoth_engine.load_api_token import load_api_token

_HOST = "127.0.0.1"
_WEB_DIRECTORY = Path(__file__).resolve().parents[3] / "app" / "web" / "dist"


def run_app_command(arguments: list[str]) -> int:
    """Serve the App on this machine only, until interrupted."""
    parser = argparse.ArgumentParser(prog="python -m warthoth_api", description=f"WarThoth App on {_HOST} only.")
    parser.add_argument("--port", type=int, default=8766)
    parser.add_argument("--data-dir", type=Path, default=Path.home() / ".warthoth" / "app")
    parser.add_argument("--web-dir", type=Path, default=_WEB_DIRECTORY)
    add_reader_arguments(parser)
    options = parser.parse_args(arguments)
    if not 0 < options.port < 65536:
        parser.error("--port must be between 1 and 65535")
    reader, limits = build_reader_from_options(parser, options)

    import uvicorn

    from .build_app import build_app
    from .session_keeper import SessionKeeper

    os.umask(0o077)
    sessions = SessionKeeper()
    data_directory = options.data_dir.expanduser()
    try:
        token = load_api_token(data_directory / "api-token")
        app = build_app(data_directory, options.web_dir.expanduser(), reader, token, sessions, options.port,
                        options.tolerance, limits)
    except (OSError, ValueError, RuntimeError) as error:
        parser.error(f"cannot use the data directory: {type(error).__name__}: {error}")
    logging.basicConfig(format="%(asctime)s %(message)s")
    logging.getLogger("warthoth_api").setLevel(logging.INFO)
    # Printed once for the person at this terminal; it is not a log record.
    print(f"http://{_HOST}:{options.port}/start#{sessions.start_code}", flush=True)
    uvicorn.run(app, host=_HOST, port=options.port, access_log=False, log_level="warning", server_header=False,
                proxy_headers=False, ws="none")
    return 0
