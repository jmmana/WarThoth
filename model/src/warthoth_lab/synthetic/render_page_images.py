"""Page images of a rendered document."""

import io

from PIL import Image

from .compute_page_breaks import compute_page_breaks

# Long amounts in many columns can push a table past the margin: shrink the text until everything fits.
_FIT = """() => {
  const limit = () => document.body.clientWidth - parseFloat(getComputedStyle(document.body).paddingRight) + 1;
  const isOutside = () => [...document.querySelectorAll('[data-field]')].some(
    element => [...element.getClientRects()].some(r => r.right > limit()));
  let size = parseFloat(getComputedStyle(document.body).fontSize);
  while (size > 7.5 && isOutside()) { size -= 0.5; document.body.style.fontSize = size + 'px'; }
}"""

_MEASURE = """() => {
  const box = element => { const r = element.getBoundingClientRect();
    return [Math.round(r.top + scrollY), Math.round(r.bottom + scrollY), Math.round(r.left), Math.round(r.right)]; };
  const head = document.querySelector('table.lines thead');
  const body = document.querySelector('.lines');
  return {height: Math.ceil(document.body.getBoundingClientRect().height),
          blocks: [...document.querySelectorAll('.keep')].map(box),
          head: head && box(head), body: body && box(body),
          forced: [...document.querySelectorAll('.new-page')].map(element => box(element)[0])};
}"""


def render_page_images(page, html: str, layout: dict, scale: float) -> list[Image.Image]:
    """Render HTML in a Playwright page and cut it into page images, repeating the table head."""
    height = layout["height"]
    page.set_viewport_size({"width": layout["width"], "height": height or 800})
    page.set_content(html)
    page.evaluate(_FIT)
    sizes = page.evaluate(_MEASURE)
    full = Image.open(io.BytesIO(page.screenshot(full_page=True))).convert("RGB")
    head = sizes["head"]
    margin = 34 + (head[1] - head[0] if head else 0)
    blocks = [(top, bottom) for top, bottom, _, _ in sizes["blocks"]]
    slices = compute_page_breaks(sizes["height"], height, blocks, margin, tuple(sizes["forced"]))
    images = []
    for number, (start, end) in enumerate(slices):
        canvas_height = height or sizes["height"]
        canvas = Image.new("RGB", (full.width, round(canvas_height * scale)), "white")
        offset = 34 if number else 0
        if number and head and sizes["body"][0] < start < sizes["body"][1]:
            box = (round(head[2] * scale), round(head[0] * scale), round(head[3] * scale), round(head[1] * scale))
            canvas.paste(full.crop(box), (box[0], round(offset * scale)))
            offset += head[1] - head[0]
        part = full.crop((0, round(start * scale), full.width, min(round(end * scale), full.height)))
        canvas.paste(part, (0, round(offset * scale)))
        images.append(canvas)
    return images
