"""Printed form of a decimal string."""


def format_decimal(value: str, number_style: str) -> str:
    """Format a contract decimal with the thousands and decimal marks of a layout."""
    sign = "-" if value.startswith("-") else ""
    whole, _, fraction = value.lstrip("-").partition(".")
    thousands, mark = {"latin": (".", ","), "us": (",", "."), "space": ("\u00a0", ",")}[number_style]
    grouped = f"{int(whole):,}".replace(",", thousands)
    return f"{sign}{grouped}{mark}{fraction}" if fraction else f"{sign}{grouped}"
