"""Entry point of `python -m warthoth_api`."""

import sys

from .run_app_command import run_app_command

sys.exit(run_app_command(sys.argv[1:]))
