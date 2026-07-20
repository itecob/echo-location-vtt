from __future__ import annotations

import threading
from pathlib import Path

from PySide6.QtCore import QObject, QTimer, Qt, Signal, Slot
from PySide6.QtGui import QAction, QColor, QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QApplication, QListWidget, QMenu, QPushButton, QSystemTrayIcon, QVBoxLayout, QWidget

from .clipboard import ClipboardPasteInjector
from .controller import DictationController, DictationState
from .history import TranscriptStore
from .voice import VoiceInputService
from .x11 import X11TextInjector


class Events(QObject):
    state_changed = Signal(str)
    error = Signal(str)


class MainThreadTextInjector(QObject):
    requested = Signal(str, object)

    def __init__(self, injector) -> None:
        super().__init__()
        self.injector = injector
        self.audit_event = lambda name, **fields: None
        self.requested.connect(self._inject, Qt.QueuedConnection)

    def type_text(self, text: str) -> None:
        completed = threading.Event()
        result: dict[str, Exception] = {}
        self.requested.emit(text, (completed, result))
        if not completed.wait(timeout=2):
            raise RuntimeError("Timed out while pasting text into the focused window.")
        if "error" in result:
            raise result["error"]

    @Slot(str, object)
    def _inject(self, text: str, request: object) -> None:
        completed, result = request
        try:
            restore = self.injector.prepare(text)
            self.audit_event("clipboard.prepared", characters=len(text))
        except Exception as exc:
            result["error"] = exc
            completed.set()
            return
        QTimer.singleShot(0, lambda: self._paste_after_publish(restore, completed, result))

    def _paste_after_publish(self, restore, completed, result: dict[str, Exception]) -> None:
        try:
            self.injector.paste()
            self.audit_event("paste.shortcut_sent", shortcut="Control+Shift+V")
            QTimer.singleShot(1000, lambda: self._restore_clipboard(restore))
        except Exception as exc:
            result["error"] = exc
        finally:
            completed.set()

    def _restore_clipboard(self, restore) -> None:
        restore()
        self.audit_event("clipboard.restore_checked")


class HotkeyListener(threading.Thread):
    def __init__(self, callback) -> None:
        super().__init__(daemon=True)
        self.callback = callback

    def run(self) -> None:
        from Xlib import X, XK, display
        dpy = display.Display()
        root = dpy.screen().root
        keycode = dpy.keysym_to_keycode(XK.string_to_keysym('space'))
        root.grab_key(keycode, X.ControlMask, True, X.GrabModeAsync, X.GrabModeAsync)
        dpy.sync()
        while True:
            event = dpy.next_event()
            if event.type == X.KeyPress and event.detail == keycode and event.state & X.ControlMask:
                self.callback()


class TrayApplication:
    def __init__(self) -> None:
        self.qt = QApplication([])
        data_dir = Path.home() / '.local' / 'share' / 'echo-location-vtt'
        self.store = TranscriptStore(data_dir / 'history.sqlite3')
        x11_injector = X11TextInjector()
        clipboard_injector = ClipboardPasteInjector(
            self.qt.clipboard(),
            x11_injector,
        )
        self.text_injector = MainThreadTextInjector(clipboard_injector)
        self.controller = DictationController(VoiceInputService(), self.text_injector, self.store)
        self.events = Events()
        self.events.state_changed.connect(self.set_state)
        self.events.error.connect(self.show_error)
        self.tray = QSystemTrayIcon(self.icon('#3b82f6'))
        self.tray.setToolTip('Echo Location VTT — idle')
        menu = QMenu()
        show_action = QAction('Show History', menu)
        show_action.triggered.connect(self.show_history)
        menu.addAction(show_action)
        quit_action = QAction('Quit', menu)
        quit_action.triggered.connect(self.qt.quit)
        menu.addAction(quit_action)
        self.tray.setContextMenu(menu)
        self.tray.show()
        HotkeyListener(self.toggle).start()

    def icon(self, color: str) -> QIcon:
        pixmap = QPixmap(32, 32)
        pixmap.fill(QColor('transparent'))
        painter = QPainter(pixmap)
        painter.setBrush(QColor(color))
        painter.setPen(QColor('white'))
        painter.drawEllipse(3, 3, 26, 26)
        painter.end()
        return QIcon(pixmap)

    def toggle(self) -> None:
        threading.Thread(target=self._toggle_worker, daemon=True).start()

    def _toggle_worker(self) -> None:
        try:
            if self.controller.state is DictationState.IDLE:
                self.events.state_changed.emit('recording')
                QApplication.beep()
            else:
                self.events.state_changed.emit('transcribing')
                QApplication.beep()
            state = self.controller.toggle()
            self.events.state_changed.emit(state.value)
        except Exception as exc:
            self.events.error.emit(str(exc))
            self.events.state_changed.emit('idle')

    def set_state(self, state: str) -> None:
        colors = {'idle': '#3b82f6', 'recording': '#ef4444', 'transcribing': '#f59e0b'}
        self.tray.setIcon(self.icon(colors[state]))
        self.tray.setToolTip(f'Echo Location VTT — {state}')

    def show_error(self, text: str) -> None:
        self.tray.showMessage('Echo Location VTT', text, QSystemTrayIcon.Warning)

    def show_history(self) -> None:
        window = QWidget()
        window.setWindowTitle('Echo Location VTT History')
        layout = QVBoxLayout(window)
        items = QListWidget()
        for transcript in self.store.list():
            items.addItem(transcript.text)
        copy_button = QPushButton('Copy selected')
        copy_button.clicked.connect(lambda: self.qt.clipboard().setText(items.currentItem().text()) if items.currentItem() else None)
        layout.addWidget(items)
        layout.addWidget(copy_button)
        window.resize(500, 400)
        window.show()
        self.window = window

    def run(self) -> int:
        return self.qt.exec()


def main() -> int:
    return TrayApplication().run()
