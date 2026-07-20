from __future__ import annotations

from typing import Protocol


class Clipboard(Protocol):
    def text(self) -> str: ...
    def setText(self, text: str) -> None: ...


class Paster(Protocol):
    def paste(self) -> None: ...


class ClipboardPasteInjector:
    def __init__(self, clipboard: Clipboard, paster: Paster) -> None:
        self.clipboard = clipboard
        self.paster = paster

    def prepare(self, text: str) -> None:
        self.clipboard.setText(text)

    def paste(self) -> None:
        self.paster.paste()
