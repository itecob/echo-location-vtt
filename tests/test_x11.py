from echo_vtt.x11 import normalize_text


def test_normalize_text_collapses_whitespace_before_x11_injection() -> None:
    assert normalize_text(' hello\n\tworld ') == 'hello world'
