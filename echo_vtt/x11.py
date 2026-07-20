from __future__ import annotations


def normalize_text(text: str) -> str:
    return " ".join(text.split())


class X11TextInjector:
    def __init__(self) -> None:
        from Xlib import X, XK, display
        from Xlib.ext import xtest
        self._X, self._XK, self._xtest = X, XK, xtest
        self._display = display.Display()

    def type_text(self, text: str) -> None:
        for character in normalize_text(text):
            keysym = self._XK.string_to_keysym(character)
            if not keysym:
                raise RuntimeError(f"Cannot type character through X11: {character!r}")
            keycode = self._display.keysym_to_keycode(keysym)
            self._xtest.fake_input(self._display, self._X.KeyPress, keycode)
            self._xtest.fake_input(self._display, self._X.KeyRelease, keycode)
        self._display.sync()

    def paste(self) -> None:
        control = self._display.keysym_to_keycode(self._XK.XK_Control_L)
        v_key = self._display.keysym_to_keycode(self._XK.XK_v)
        shift = self._display.keysym_to_keycode(self._XK.XK_Shift_L)
        self._xtest.fake_input(self._display, self._X.KeyPress, control)
        self._xtest.fake_input(self._display, self._X.KeyPress, shift)
        self._xtest.fake_input(self._display, self._X.KeyPress, v_key)
        self._xtest.fake_input(self._display, self._X.KeyRelease, v_key)
        self._xtest.fake_input(self._display, self._X.KeyRelease, shift)
        self._xtest.fake_input(self._display, self._X.KeyRelease, control)
        self._display.sync()
