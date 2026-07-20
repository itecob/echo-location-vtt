from __future__ import annotations

from pathlib import Path

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QListWidget, QPushButton, QSystemTrayIcon, QVBoxLayout, QWidget

from .app import TrayApplication
from .audit import AuditStore
from .controller import DictationController, DictationState


class AuditedController(DictationController):
    def __init__(self, recorder, injector, store, audit: AuditStore) -> None:
        super().__init__(recorder, injector, store)
        self.audit = audit

    def toggle(self) -> DictationState:
        if self.state is DictationState.IDLE:
            return super().toggle()
        if self.state is DictationState.RECORDING:
            self.state = DictationState.TRANSCRIBING
            recording = self._recording
            self._recording = None
            if recording is None:
                raise RuntimeError('E_STATE: recording session was lost')
            text = ' '.join(recording.stop_and_transcribe().split())
            if text:
                self.audit.record_transcript(text)
                self.store.add(text)
                self.injector.type_text(text)
            self.state = DictationState.IDLE
        return self.state


def main() -> int:
    app = TrayApplication()
    data_dir = Path.home() / '.local' / 'share' / 'echo-location-vtt'
    audit = AuditStore(data_dir)
    original = app.controller
    app.controller = AuditedController(original.recorder, original.injector, original.store, audit)

    def audit_error(message: str) -> None:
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

    errors_action = QAction('Error Logs', app.tray.contextMenu())
    errors_action.triggered.connect(show_errors)
    app.tray.contextMenu().insertAction(app.tray.contextMenu().actions()[-1], errors_action)
    app.events.error.connect(audit_error)
    return app.run()
