import pytest

from warthoth_lab.ubl.is_wrapped_text_visible import is_wrapped_text_visible

PAGE = frozenset("servicio 2 100.000 de transporte 50.000 urbano capac itacion".split())


@pytest.mark.parametrize("text, is_visible", [
    ("Servicio de transporte urbano", True),
    ("Capacitación urbano", True),
    ("Servicio de mensajería", False),
    ("", False),
])
def test_text_broken_over_table_rows(text, is_visible):
    assert is_wrapped_text_visible(text, PAGE) is is_visible
