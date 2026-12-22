"""Coefficients of a perspective transform for Pillow."""


def compute_perspective_coefficients(source: list[tuple], target: list[tuple]) -> list[float]:
    """Solve the eight coefficients that map each target corner back to its source corner."""
    rows = []
    for (x, y), (u, v) in zip(target, source):
        rows.append([x, y, 1, 0, 0, 0, -u * x, -u * y, u])
        rows.append([0, 0, 0, x, y, 1, -v * x, -v * y, v])
    for column in range(8):
        pivot = max(range(column, 8), key=lambda row: abs(rows[row][column]))
        rows[column], rows[pivot] = rows[pivot], rows[column]
        for row in range(8):
            if row != column:
                factor = rows[row][column] / rows[column][column]
                rows[row] = [value - factor * other for value, other in zip(rows[row], rows[column])]
    return [rows[row][8] / rows[row][row] for row in range(8)]
