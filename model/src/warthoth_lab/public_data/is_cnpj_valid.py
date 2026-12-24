"""Check digits of a Brazilian company number."""


def is_cnpj_valid(digits: str) -> bool:
    """Return whether 14 digits end with their two correct check digits."""
    if len(digits) != 14 or not digits.isdigit() or len(set(digits)) == 1:
        return False
    for length in (12, 13):
        weights = [*range(length - 7, 1, -1), *range(9, 1, -1)]
        rest = sum(int(digit) * weight for digit, weight in zip(digits, weights)) % 11
        if int(digits[length]) != (0 if rest < 2 else 11 - rest):
            return False
    return True
