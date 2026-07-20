from __future__ import annotations

from pathlib import Path

import echo_vtt.app as app_module
from .audit import AuditStore
from .hotkey_diagnostic import DiagnosticHotkeyListener


class NoopHotkeyListener:
    def __init__(self, callback) -> None:
        self.callback = callback

    def start(self) -> None:
        return None


def main() -> int:
    app_module.HotkeyListener = NoopHotkeyListener
    app = app_module.TrayApplication()
    audit = AuditStore(Path.home() / '.local' / 'share' / 'echo-location-vtt')
    DiagnosticHotkeyListener(app.toggle, audit).start()
    return app.run()
