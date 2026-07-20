from __future__ import annotations

from typing import Callable, Protocol


class Clipboard(Protocol):
    def text(self) -> str: ...
    def setText(self, text: str) -> None: ...


class Paster(Protocol):
    def paste(self) -> None: ...


class ClipboardPasteInjector:
    def __init__(self, clipboard: Clipboard, paster: Paster) -> None:
        self.clipboard = clipboard
        self.paster = paster

    def prepare(self, text: str) -> Callable[[], None]:
        previous = self.clipboard.text()
        self.clipboard.setText(text)

        def restore() -> None:
            if self.clipboard.text() == text:
                self.clipboard.setText(previous)

        return restore

    def paste(self) -> None:
        self.paster.paste()
