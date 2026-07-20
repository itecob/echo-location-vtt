from echo_vtt.clipboard import ClipboardPasteInjector


class FakeClipboard:
    def __init__(self, text: str) -> None:
        self.value = text

    def text(self) -> str:
        return self.value

    def setText(self, text: str) -> None:
        self.value = text


class FakePaster:
    def __init__(self) -> None:
        self.calls = 0

    def paste(self) -> None:
        self.calls += 1


def test_paste_preserves_full_long_text_and_restores_prior_clipboard() -> None:
    clipboard = FakeClipboard("user clipboard")
    paster = FakePaster()
    callbacks = []
    injector = ClipboardPasteInjector(clipboard, paster, callbacks.append)
    text = "long transcription with % and unicode ✓ " * 100

    injector.type_text(text)

    assert clipboard.text() == text
    assert paster.calls == 1
    callbacks.pop()()
    assert clipboard.text() == "user clipboard"


def test_restore_does_not_overwrite_newer_clipboard_content() -> None:
    clipboard = FakeClipboard("user clipboard")
    paster = FakePaster()
    callbacks = []
    injector = ClipboardPasteInjector(clipboard, paster, callbacks.append)

    injector.type_text("dictation")
    clipboard.setText("new user copy")
    callbacks.pop()()

    assert clipboard.text() == "new user copy"
