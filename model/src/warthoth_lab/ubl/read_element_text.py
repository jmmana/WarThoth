"""Text of one element found by its exact path."""

from xml.etree.ElementTree import Element

from .ubl_namespaces import NAMESPACES


def read_element_text(parent: Element | None, path: str) -> str | None:
    """Return the collapsed text at an exact child path, or None when missing or blank."""
    element = None if parent is None else parent.find(path, NAMESPACES)
    if element is None or element.text is None:
        return None
    return " ".join(element.text.split()) or None
