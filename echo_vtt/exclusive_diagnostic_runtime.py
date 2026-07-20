from __future__ import annotations

from pathlib import Path

import echo_vtt.app as app_module
from .audit import AuditStore
from .clean_diagnostic_runtime import NoopHotkeyListener
from .hotkey_exclusive import ExclusiveHotkeyListener


def main() -> int:
    app_module.HotkeyListener = NoopHotkeyListener
    app = app_module.TrayApplication()
    audit = AuditStore(Path.home() / '.local' / 'share' / 'echo-location-vtt')
    ExclusiveHotkeyListener(app.toggle, audit).start()
    return app.run()
