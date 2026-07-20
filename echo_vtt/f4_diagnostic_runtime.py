from __future__ import annotations

from pathlib import Path
import threading

import echo_vtt.app as app_module
from .audit import AuditStore
from .clean_diagnostic_runtime import NoopHotkeyListener


class F4Listener(threading.Thread):
    def __init__(self, callback, audit: AuditStore) -> None:
        super().__init__(daemon=True)
        self.callback, self.audit = callback, audit

    def run(self) -> None:
        try:
            from Xlib import X, XK, display
            dpy = display.Display()
            root = dpy.screen().root
            keycode = dpy.keysym_to_keycode(XK.string_to_keysym('F4'))
            root.grab_key(keycode, 0, False, X.GrabModeAsync, X.GrabModeAsync)
            dpy.sync()
            self.audit._event('hotkey.listener_ready', key='F4')
            while True:
                event = dpy.next_event()
                if event.type == X.KeyPress and event.detail == keycode:
                    self.audit._event('hotkey.pressed', key='F4')
                    self.callback()
        except Exception as exc:
            self.audit.record_error('E_HOTKEY_X11', f'{type(exc).__name__}: {exc}')


def main() -> int:
    app_module.HotkeyListener = NoopHotkeyListener
    app = app_module.TrayApplication()
    audit = AuditStore(Path.home() / '.local' / 'share' / 'echo-location-vtt')
    F4Listener(app.toggle, audit).start()
    return app.run()
