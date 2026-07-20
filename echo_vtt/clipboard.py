from __future__ import annotations

from typing import Callable, Protocol


class Clipboard(Protocol):
    def text(self) -> str: ...
    def setText(self, text: str) -> None: ...


class Paster(Protocol):
    def paste(self) -> None: ...


class ClipboardPasteInjector:
    def __init__(self, clipboard: Clipboard, paster: Paster, schedule_restore: Callable[[Callable[[], None]], None]) -> None:
        self.clipboard = clipboard
        self.paster = paster
        self.schedule_restore = schedule_restore

    def type_text(self, text: str) -> None:
        previous = self.clipboard.text()
        self.clipboard.setText(text)
        self.paster.paste()

        def restore() -> None:
            if self.clipboard.text() == text:
                self.clipboard.setText(previous)

        self.schedule_restore(restore)
