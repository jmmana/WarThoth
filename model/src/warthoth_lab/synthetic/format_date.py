"""Printed form of an ISO date."""

_MONTHS = {
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre",
    "en": "January February March April May June July August September October November December",
    "fr": "janvier février mars avril mai juin juillet août septembre octobre novembre décembre",
    "de": "Januar Februar März April Mai Juni Juli August September Oktober November Dezember",
    "it": "gennaio febbraio marzo aprile maggio giugno luglio agosto settembre ottobre novembre dicembre",
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro",
}
_LONG = {"es": "{day} de {name} de {year}", "pt": "{day} de {name} de {year}", "de": "{day}. {name} {year}"}


def format_date(value: str, date_style: str, language: str = "es") -> str:
    """Format a contract date the way a layout prints it."""
    year, month, day = value.split("-")
    name = _MONTHS[language].split()[int(month) - 1]
    return {
        "slash": f"{day}/{month}/{year}",
        "dash": f"{day}-{month}-{year}",
        "dot": f"{day}.{month}.{year}",
        "iso": value,
        "long": _LONG.get(language, "{day} {name} {year}").format(day=int(day), name=name, year=year),
        "month": f"{day}-{name[:3]}-{year}",
        "us_slash": f"{month}/{day}/{year}",
        "us_long": f"{name} {int(day)}, {year}",
    }[date_style]
