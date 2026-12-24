"""Page cuts that never cross a row or block."""


def compute_page_breaks(total_height: int, page_height: int, blocks: list[tuple[int, int]],
                        margin: int, forced: tuple[int, ...] = ()) -> list[tuple[int, int]]:
    """Split a tall render into vertical slices; a page height of zero keeps one slice."""
    if not page_height or (total_height <= page_height and not forced):
        return [(0, total_height)]
    slices = []
    start = 0
    while start < total_height:
        room = page_height - (margin * 2 if start else margin)
        end = min(start + room, total_height, *(top for top in forced if top > start))
        if end < total_height:
            crossing = [top for top, bottom in blocks if start < top < end < bottom]
            while crossing:
                end = min(crossing)
                crossing = [top for top, bottom in blocks if start < top < end < bottom]
        slices.append((start, end))
        start = end
    return slices
