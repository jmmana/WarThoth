"""Repair of the brackets of a teacher answer."""

_CLOSERS = {"{": "}", "[": "]"}


def repair_json_brackets(answer: str) -> str:
    """Close what a mismatched bracket left open and drop closers without an opener; no value is changed."""
    start = answer.find("{")
    if start < 0:
        return answer
    repaired, opened, is_text, is_escaped = [], [], False, False
    for character in answer[start:]:
        if is_text:
            is_text = character != '"' or is_escaped
            is_escaped = character == "\\" and not is_escaped
        elif character == '"':
            is_text = True
        elif character in _CLOSERS:
            opened.append(_CLOSERS[character])
        elif character in "}]":
            if character not in opened:
                continue
            while opened[-1] != character:
                repaired.append(opened.pop())
            opened.pop()
        repaired.append(character)
        # The object ends here; the rest is a fence or a comment.
        if not opened:
            break
    return "".join(repaired)
