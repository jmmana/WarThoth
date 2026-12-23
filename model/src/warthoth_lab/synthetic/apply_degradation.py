"""Simulated scan and phone photo damage, repeatable from its seed."""

import io
import random

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from .compute_perspective_coefficients import compute_perspective_coefficients


def _add_noise(image: Image.Image, generator: random.Random, weight: float) -> Image.Image:
    """Blend seeded grain into an image."""
    grain = Image.frombytes("L", image.size, generator.randbytes(image.width * image.height)).convert("RGB")
    return Image.blend(image, grain, weight)


def _encode_jpeg(image: Image.Image, quality: int) -> Image.Image:
    """Pass an image through JPEG compression."""
    buffer = io.BytesIO()
    image.save(buffer, "JPEG", quality=quality)
    return Image.open(buffer).convert("RGB")


def _apply_photo(image: Image.Image, generator: random.Random, strength: float) -> Image.Image:
    """Put the page on a table, tilted, shaded and slightly out of focus."""
    border = round(image.width * 0.07)
    width, height = image.width + border * 2, image.height + border * 2
    table = tuple(generator.randint(50, 130) for _ in range(3))
    corners = [(0, 0), (image.width, 0), (image.width, image.height), (0, image.height)]
    reach = border * 0.9 * strength
    moved = [(border + x + generator.uniform(-reach, reach), border + y + generator.uniform(-reach, reach))
             for x, y in corners]
    coefficients = compute_perspective_coefficients(corners, moved)
    page = image.convert("RGBA").transform((width, height), Image.Transform.PERSPECTIVE, coefficients,
                                           Image.Resampling.BICUBIC, fillcolor=(0, 0, 0, 0))
    photo = Image.new("RGB", (width, height), table)
    photo.paste(page, (0, 0), page)
    shade = Image.linear_gradient("L").rotate(generator.choice((0, 90, 180, 270))).resize(photo.size)
    shade = shade.point(lambda level: 255 - int(level * 0.35 * strength))
    blob = Image.new("L", photo.size, 255)
    left, top = generator.randrange(width), generator.randrange(height)
    ImageDraw.Draw(blob).ellipse((left - width // 3, top - height // 4, left + width // 3, top + height // 4),
                                 fill=255 - int(55 * strength))
    blob = blob.filter(ImageFilter.GaussianBlur(width // 12))
    photo = ImageChops.multiply(photo, ImageChops.multiply(shade, blob).convert("RGB"))
    photo = photo.filter(ImageFilter.GaussianBlur(0.9 * strength))
    photo = _add_noise(photo, generator, 0.09 * strength)
    return _encode_jpeg(photo, round(85 - 40 * strength))


def _apply_scan(image: Image.Image, generator: random.Random, strength: float) -> Image.Image:
    """Turn the page gray, slightly rotated and grainy."""
    scan = image.convert("L").convert("RGB").rotate(
        generator.uniform(-1.8, 1.8) * strength, Image.Resampling.BICUBIC, expand=True, fillcolor=(236, 236, 236))
    scan = scan.filter(ImageFilter.GaussianBlur(0.5 * strength))
    scan = _add_noise(scan, generator, 0.07 * strength)
    return _encode_jpeg(scan, round(80 - 35 * strength))


def apply_degradation(image: Image.Image, name: str, strength: float, seed: str) -> Image.Image:
    """Apply the named degradation (clean, scan or photo) to one page."""
    if name == "clean":
        return image
    generator = random.Random(seed)
    degrade = {"scan": _apply_scan, "photo": _apply_photo}[name]
    return degrade(image, generator, strength)
