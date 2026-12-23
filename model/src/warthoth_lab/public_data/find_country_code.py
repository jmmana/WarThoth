"""Country code of a printed place."""

_CODES = {"us": "US", "usa": "US", "united states": "US", "india": "IN", "ind": "IN", "in": "IN", "egypt": "EG",
          "eg": "EG", "egy": "EG", "canada": "CA", "can": "CA", "ca": "CA", "united kingdom": "GB", "uk": "GB",
          "malaysia": "MY", "my": "MY", "australia": "AU", "singapore": "SG", "indonesia": "ID", "france": "FR",
          "saudi arabia": "SA", "spain": "ES", "bangladesh": "BD", "philippines": "PH", "italy": "IT",
          "united arab emirates": "AE", "china": "CN", "vietnam": "VN", "poland": "PL", "mexico": "MX",
          "germany": "DE", "thailand": "TH", "colombia": "CO", "brazil": "BR", "portugal": "PT"}


def find_country_code(place: str) -> str | None:
    """Return the code of a place written as country-city, or None when it is not known."""
    return _CODES.get(place.split("-")[0].strip().lower())
