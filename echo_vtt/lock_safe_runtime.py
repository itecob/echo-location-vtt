from __future__ import annotations

import threading

import echo_vtt.app as app_module


class LockSafeHotkeyListener(threading.Thread):
    def __init__(self, callback) -> None:
        super().__init__(daemon=True)
        self.callback = callback

    def run(self) -> None:
        from Xlib import X, XK, display
        dpy = display.Display()
        root = dpy.screen().root
        keycode = dpy.keysym_to_keycode(XK.string_to_keysym('space'))
        for ignored_mask in (0, X.LockMask, X.Mod2Mask, X.LockMask | X.Mod2Mask):
            root.grab_key(
                keycode,
                X.ControlMask | ignored_mask,
                True,
                X.GrabModeAsync,
                X.GrabModeAsync,
            )
        dpy.sync()
        while True:
            event = dpy.next_event()
            if event.type == X.KeyPress and event.detail == keycode and event.state & X.ControlMask:
                self.callback()


def main() -> int:
    app_module.HotkeyListener = LockSafeHotkeyListener
    return app_module.main()
