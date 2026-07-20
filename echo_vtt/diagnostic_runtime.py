from __future__ import annotations

from pathlib import Path

from .app import TrayApplication
from .audit import AuditStore
from .hotkey_diagnostic import DiagnosticHotkeyListener


def main() -> int:
    app = TrayApplication()
    audit = AuditStore(Path.home() / '.local' / 'share' / 'echo-location-vtt')
    DiagnosticHotkeyListener(app.toggle, audit).start()
    return app.run()
