from __future__ import annotations

from Xlib import XK


_PUNCTUATION = {
    " ": XK.XK_space,
    ",": XK.XK_comma,
    ".": XK.XK_period,
    "!": XK.XK_exclam,
    "?": XK.XK_question,
    chr(39): XK.XK_apostrophe,
    "-": XK.XK_minus,
    ":": XK.XK_colon,
    ";": XK.XK_semicolon,
}


def character_keysym(character: str) -> int:
    return _PUNCTUATION.get(character, XK.string_to_keysym(character))


class RobustX11TextInjector:
    def __init__(self) -> None:
        from Xlib import X, display
        from Xlib.ext import xtest
        self._X, self._xtest, self._display = X, xtest, display.Display()

    def type_text(self, text: str) -> None:
        for character in " ".join(text.split()):
            keysym = character_keysym(character)
            if not keysym:
                raise RuntimeError(f"E_INJECTION_UNSUPPORTED: {character!r}")
            keycode = self._display.keysym_to_keycode(keysym)
            levels = self._display.get_keyboard_mapping(keycode, 1)[0]
            shift = keysym in levels and levels.index(keysym) % 2 == 1
            if shift:
                self._xtest.fake_input(self._display, self._X.KeyPress, self._display.keysym_to_keycode(XK.XK_Shift_L))
            self._xtest.fake_input(self._display, self._X.KeyPress, keycode)
            self._xtest.fake_input(self._display, self._X.KeyRelease, keycode)
            if shift:
                self._xtest.fake_input(self._display, self._X.KeyRelease, self._display.keysym_to_keycode(XK.XK_Shift_L))
        self._display.sync()

    def paste(self) -> None:
        control = self._display.keysym_to_keycode(XK.XK_Control_L)
        v_key = self._display.keysym_to_keycode(XK.XK_v)
        shift = self._display.keysym_to_keycode(XK.XK_Shift_L)
        self._xtest.fake_input(self._display, self._X.KeyPress, control)
        self._xtest.fake_input(self._display, self._X.KeyPress, shift)
        self._xtest.fake_input(self._display, self._X.KeyPress, v_key)
        self._xtest.fake_input(self._display, self._X.KeyRelease, v_key)
        self._xtest.fake_input(self._display, self._X.KeyRelease, shift)
        self._xtest.fake_input(self._display, self._X.KeyRelease, control)
        self._display.sync()
