"""Split of one FATURA template."""


def choose_fatura_split(template: int) -> str:
    """Keep every invoice of one template in the same split: 40 train, 5 validation and 5 test templates."""
    return {0: "test", 5: "validation"}.get(template % 10, "train")
