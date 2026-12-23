"""Turning of PNG, JPEG or PDF bytes into page images."""

import io

import pypdfium2 as pdfium
from PIL import Image, ImageOps

from .engine_error import EngineError
from .input_limits import InputLimits

_IMAGE_SIGNATURES = (b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff")


def _check_pixels(width: float, height: float, limits: InputLimits) -> None:
    """Reject a page above the pixel limit before its pixels are allocated."""
    if width * height > limits.max_pixels:
        raise EngineError("input", "too_many_pixels", f"A page exceeds {limits.max_pixels} pixels.")


def _decode_image(data: bytes, limits: InputLimits) -> Image.Image:
    """Decode one image fully, upright and over a white background."""
    with Image.open(io.BytesIO(data), formats=("PNG", "JPEG")) as source:
        _check_pixels(source.width, source.height, limits)
        upright = ImageOps.exif_transpose(source).convert("RGBA")
    # A plain RGB conversion would turn transparent areas black.
    page = Image.new("RGBA", upright.size, "white")
    page.alpha_composite(upright)
    return page.convert("RGB")


def _render_pdf(data: bytes, limits: InputLimits) -> list[Image.Image]:
    """Render every page of a PDF."""
    document = pdfium.PdfDocument(data)
    try:
        # Without this, values typed into form fields are not drawn.
        document.init_forms()
        if not len(document):
            raise EngineError("input", "no_pages", "The PDF has no pages.")
        if len(document) > limits.max_pages:
            raise EngineError("input", "too_many_pages", f"The PDF exceeds {limits.max_pages} pages.")
        scale = limits.pdf_dpi / 72
        pages = []
        for index in range(len(document)):
            page = document[index]
            width, height = page.get_size()
            _check_pixels(width * scale, height * scale, limits)
            pages.append(page.render(scale=scale).to_pil().convert("RGB"))
        return pages
    finally:
        document.close()


def render_input_pages(data: bytes, limits: InputLimits) -> list[Image.Image]:
    """Render the pages of a file whose format is recognised by its content, not its name."""
    is_pdf = data.startswith(b"%PDF-")
    if not is_pdf and not data.startswith(_IMAGE_SIGNATURES):
        raise EngineError("input", "unsupported_format", "Only PNG, JPEG and PDF are accepted.")
    try:
        return _render_pdf(data, limits) if is_pdf else [_decode_image(data, limits)]
    except EngineError:
        raise
    except Image.DecompressionBombError as error:
        raise EngineError("input", "too_many_pixels", "The image is too large to decode.") from error
    except Exception as error:  # Decoders raise many types on damaged or encrypted files.
        raise EngineError("input", "damaged_file", f"The file cannot be decoded: {type(error).__name__}.") from error
