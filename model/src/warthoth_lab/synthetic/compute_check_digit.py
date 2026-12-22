"""DIAN check digit of a Colombian NIT."""

_WEIGHTS = (3, 7, 13, 17, 19, 23, 29, 37, 41, 43, 47, 53, 59, 67, 71)


def compute_check_digit(number: str) -> int:
    """Compute the modulo 11 check digit of a NIT without its check digit."""
    remainder = sum(int(digit) * weight for digit, weight in zip(reversed(number), _WEIGHTS)) % 11
    return remainder if remainder < 2 else 11 - remainder
