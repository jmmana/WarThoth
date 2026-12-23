"""Field names of a teacher answer that changes their capital letters."""


def _lower_keys(value: object) -> object:
    """Write every key in lower case, at any depth."""
    if isinstance(value, dict):
        return {str(key).lower(): _lower_keys(item) for key, item in value.items()}
    return [_lower_keys(item) for item in value] if isinstance(value, list) else value


def unify_answer_keys(answer: dict) -> dict:
    """Return the answer with lower case keys and a party written as plain text turned into its name."""
    unified = _lower_keys(answer)
    return unified | {party: {"name": unified[party]} for party in ("issuer", "receiver")
                      if isinstance(unified.get(party), str)}
