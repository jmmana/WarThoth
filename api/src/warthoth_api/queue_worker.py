"""Background processing of the queue."""

import io
import logging
import threading
from decimal import Decimal

from warthoth_engine.engine_error import EngineError
from warthoth_engine.extract_invoice import extract_invoice
from warthoth_engine.input_limits import InputLimits
from warthoth_engine.is_xml_content import is_xml_content
from warthoth_engine.is_zip_content import is_zip_content
from warthoth_engine.page_reader import PageReader
from warthoth_engine.render_input_pages import render_input_pages

from .data_directory import DataDirectory
from .document_store import DocumentStore
from .read_zip_pdf_files import read_zip_pdf_files

_LOGGER = logging.getLogger("warthoth_api")


class QueueWorker:
    """One thread that reads queued documents in order with the single loaded reader."""

    def __init__(self, store: DocumentStore, files: DataDirectory, reader: PageReader | None, tolerance: Decimal,
                 limits: InputLimits) -> None:
        """Keep what the Engine needs."""
        self._store, self._files, self._reader = store, files, reader
        self._tolerance, self._limits = tolerance, limits
        self._wake, self._stop = threading.Event(), threading.Event()
        self._thread = threading.Thread(target=self._run, daemon=True, name="warthoth-worker")

    def start(self) -> None:
        """Requeue interrupted work and begin."""
        self._store.update_interrupted()
        self._thread.start()

    def wake(self) -> None:
        """Say that the queue has work."""
        self._wake.set()

    def stop(self) -> None:
        """Finish the current document, for a bounded time; unfinished work is requeued at next start."""
        self._stop.set()
        self._wake.set()
        self._thread.join(timeout=10)

    def _run(self) -> None:
        """Process until stopped; no failure ends the loop."""
        while not self._stop.is_set():
            self._wake.clear()
            try:
                document_id = self._store.take_next()
                if document_id:
                    self._process(document_id)
                    continue
            except Exception as error:  # A traceback could carry document content.
                _LOGGER.error("worker failed: %s", type(error).__name__)
            self._wake.wait(1)

    def _process(self, document_id: str) -> None:
        """Read one document and keep the result; a deleted document is dropped."""
        try:
            path = self._files.get_original_path(document_id)
            result = extract_invoice(path, self._reader, self._tolerance, self._limits)
            source, pages = self._render_pages(path.read_bytes(), result)
            with self._store.lock:
                if document_id not in self._store.list_ids():
                    return
                self._files.write_pages(document_id, pages)
                self._store.save_reading(document_id, result, source, len(pages))
        except Exception as error:
            _LOGGER.error("document %s failed: %s", document_id, type(error).__name__)
            if document_id in self._store.list_ids():
                failure = {"stage": "app", "code": "unexpected_error", "message": type(error).__name__}
                self._store.save_reading(document_id, {"failure": failure, "document": None, "metadata": {}},
                                         None, 0)
            return
        _LOGGER.info("document %s decision=%s code=%s", document_id, result["decision"],
                     result["failure"] and result["failure"]["code"])

    def _render_pages(self, data: bytes, result: dict) -> tuple[str | None, list[bytes]]:
        """Return the source kind and the page images; an XML has pages only when its ZIP brings a PDF."""
        if is_xml_content(data):
            return "xml", []
        if is_zip_content(data):
            return self._render_zip_pages(data)
        try:
            return "pages", self._encode_pages(data)
        except EngineError:
            return None, []

    def _render_zip_pages(self, data: bytes) -> tuple[str | None, list[bytes]]:
        """Render the PDF files of a ZIP; a refused package has no source, a bad PDF no pages."""
        try:
            documents = read_zip_pdf_files(data, self._limits.max_bytes)
        except EngineError:
            return None, []
        pages = []
        for document in documents:
            try:
                pages += self._encode_pages(document)
            except EngineError:
                continue
            # The page limit holds for the whole package; a partial set of pages would mislead.
            if len(pages) > self._limits.max_pages:
                return "xml", []
        return "xml", pages

    def _encode_pages(self, data: bytes) -> list[bytes]:
        """Render one PDF or image and encode every page as PNG."""
        pages = []
        for image in render_input_pages(data, self._limits):
            buffer = io.BytesIO()
            image.save(buffer, "PNG")
            pages.append(buffer.getvalue())
        return pages
