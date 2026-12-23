"""Construction of the reader and limits chosen on the command line."""

import argparse

from .engine_error import EngineError
from .input_limits import InputLimits
from .models import find_active_model
from .page_reader import PageReader
from .replay_reader import ReplayReader
from .transformers_reader import TransformersReader


def build_reader_from_options(parser: argparse.ArgumentParser,
                              options: argparse.Namespace) -> tuple[PageReader | None, InputLimits]:
    """Build the reader, if any, and the input limits; exit on an unusable choice."""
    if options.adapter and not options.model:
        parser.error("--adapter needs --model")
    if options.adapter and options.model == "active":
        parser.error("--adapter cannot be used with --model active")
    reader = None
    try:
        if options.replay:
            reader = ReplayReader(options.replay.read_text(encoding="utf-8"), options.replay_is_cut)
        elif options.model == "active":
            active = find_active_model()
            if active is None:
                parser.error("no active model; choose one with python -m warthoth_engine.models activate")
            reader = TransformersReader(*active, options.can_download)
        elif options.model:
            reader = TransformersReader(options.model, options.adapter, options.can_download)
    except (OSError, UnicodeError) as error:
        parser.error(f"cannot read the saved answer or adapter: {type(error).__name__}")
    except EngineError as error:
        parser.error(error.message)
    limits = InputLimits(options.max_bytes, options.max_pages, options.max_pixels, options.pdf_dpi,
                         options.max_lines)
    return reader, limits
