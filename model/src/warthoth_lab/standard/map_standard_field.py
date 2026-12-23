"""Translation of a dotted field name to the standard invoice."""

from .map_standard_path import map_standard_path


def map_standard_field(name: str) -> list[str]:
    """Return the standard dotted names of an internal one; a code is both a type and a name there."""
    is_list = name.split(".")[0] == "lines"
    # Paths carry a row number that dotted names leave out.
    path = "/" + name.replace(".", "/")
    if is_list and "." in name:
        path = path.replace("/lines/", "/lines/0/", 1)
    mapped = map_standard_path(path).strip("/").replace("lines/0/", "lines/").replace("/", ".")
    if name.endswith("taxes.code"):
        return [mapped, mapped.removesuffix("type") + "name"]
    # Whether a tax is a withholding is part of its type, which the code already covers.
    return [] if name.endswith(".is_withholding") else [mapped]
