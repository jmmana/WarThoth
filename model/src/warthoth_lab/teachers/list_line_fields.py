"""Line fields a teacher can propose."""

from ..standard.field_names import LINE


def list_line_fields() -> list[str]:
    """List the fields of one line, with its taxes as one unit."""
    return [*LINE, "taxes"]
