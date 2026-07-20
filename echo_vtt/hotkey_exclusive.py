from __future__ import annotations

import threading

from .audit import AuditStore


class ExclusiveHotkeyListener(threading.Thread):
    def __init__(self, callback, audit: AuditStore) -> None:
        super().__init__(daemon=True)
        self.callback = callback
        self.audit = audit

    def run(self) -> None:
        try:
            from Xlib import X, XK, display
            dpy = display.Display()
            root = dpy.screen().root
            keycode = dpy.keysym_to_keycode(XK.string_to_keysym('space'))
            root.grab_key(keycode, X.ControlMask, False, X.GrabModeAsync, X.GrabModeAsync)
            dpy.sync()
            self.audit._event('hotkey.listener_ready', key='Control+space', owner_events=False)
            while True:
                event = dpy.next_event()
                if event.type == X.KeyPress and event.detail == keycode and event.state & X.ControlMask:
                    self.audit._event('hotkey.pressed', key='Control+space')
                    self.callback()
        except Exception as exc:
            self.audit.record_error('E_HOTKEY_X11', f'{type(exc).__name__}: {exc}')
