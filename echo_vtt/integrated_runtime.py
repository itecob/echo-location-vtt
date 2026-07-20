from __future__ import annotations

from pathlib import Path
import threading

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QListWidget, QPushButton, QVBoxLayout, QWidget

import echo_vtt.app as app_module
from .audit import AuditStore
from .robust_x11 import RobustX11TextInjector


class LockTolerantHotkeyListener(threading.Thread):
    def __init__(self, callback) -> None:
        super().__init__(daemon=True)
        self.callback = callback

    def run(self) -> None:
        from Xlib import X, XK, display
        dpy = display.Display()
        root = dpy.screen().root
        keycode = dpy.keysym_to_keycode(XK.string_to_keysym('space'))
        lock_masks = (X.LockMask, X.Mod2Mask, X.Mod3Mask, X.Mod5Mask)
        for combination in range(1 << len(lock_masks)):
            modifiers = X.ControlMask
            for index, mask in enumerate(lock_masks):
                if combination & (1 << index):
                    modifiers |= mask
            root.grab_key(keycode, modifiers, True, X.GrabModeAsync, X.GrabModeAsync)
        dpy.sync()
        while True:
            event = dpy.next_event()
            if event.type == X.KeyPress and event.detail == keycode and event.state & X.ControlMask:
                self.callback()


def main() -> int:
    app_module.HotkeyListener = LockTolerantHotkeyListener
    app_module.X11TextInjector = RobustX11TextInjector
    app = app_module.TrayApplication()
    audit = AuditStore(Path.home() / '.local' / 'share' / 'echo-location-vtt')
    app.text_injector.audit_event = audit._event

    def record_error(message: str) -> None:
        audit.record_error('E_DICTATION', message)
        app.tray.setIcon(app.icon('#f59e0b'))
        app.tray.setToolTip('Echo Location VTT — unresolved error')

    def show_errors() -> None:
        window = QWidget()
        window.setWindowTitle('Echo Location VTT — Unresolved Errors')
        layout = QVBoxLayout(window)
        items = QListWidget()
        errors = audit.unresolved_errors()
        for error in errors:
            items.addItem(f'{error.code}: {error.message}')
        resolve = QPushButton('Mark selected resolved')
        def resolve_selected() -> None:
            row = items.currentRow()
            if row >= 0:
                audit.resolve_error(errors[row].id)
                items.takeItem(row)
                if not audit.unresolved_errors():
                    app.set_state('idle')
        resolve.clicked.connect(resolve_selected)
        layout.addWidget(items)
        layout.addWidget(resolve)
        window.resize(640, 360)
        window.show()
        app.error_window = window

    action = QAction('Error Logs', app.tray.contextMenu())
    action.triggered.connect(show_errors)
    app.tray.contextMenu().insertAction(app.tray.contextMenu().actions()[-1], action)
    app.events.error.connect(record_error)
    return app.run()
