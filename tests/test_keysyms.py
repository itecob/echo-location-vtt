from echo_vtt.robust_x11 import character_keysym


def test_character_keysym_supports_dictation_punctuation() -> None:
    assert character_keysym(' ') != 0
    assert character_keysym(',') != 0
    assert character_keysym('.') != 0
    assert character_keysym('!') != 0
    assert character_keysym('?') != 0
