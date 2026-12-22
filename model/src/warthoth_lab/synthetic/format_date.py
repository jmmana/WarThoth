"""Printed form of an ISO date."""

_MONTHS = ("enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre",
           "noviembre", "diciembre")


def format_date(value: str, date_style: str) -> str:
    """Format a contract date the way a layout prints it."""
    year, month, day = value.split("-")
    name = _MONTHS[int(month) - 1]
    return {
        "slash": f"{day}/{month}/{year}",
        "dash": f"{day}-{month}-{year}",
        "iso": value,
        "long": f"{int(day)} de {name} de {year}",
        "month": f"{day}-{name[:3]}-{year}",
    }[date_style]
