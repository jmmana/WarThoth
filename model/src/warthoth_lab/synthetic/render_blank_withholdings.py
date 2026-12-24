"""HTML of withholding rows that a form prints and nobody filled."""

from html import escape


def render_blank_withholdings(withholdings: dict, wording: dict) -> str:
    """Render the names with an empty value; nothing is printed unless the rows are blank."""
    if withholdings["mode"] != "blank":
        return ""
    names = [name or wording[code] for code, name in withholdings["rows"]]
    if withholdings["has_total"]:
        names.append(wording.get("withholding_total", names[0]))
    rows = "".join(f'<div style="display:flex;justify-content:space-between;gap:12px;padding:2px 0">'
                   f'<span>{escape(name)}</span><span>{withholdings["blank"]}</span></div>' for name in names)
    return f'<div class="keep" style="width:60%;margin:0 0 14px auto">{rows}</div>'
