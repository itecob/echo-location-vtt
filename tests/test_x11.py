from echo_vtt.x11 import normalize_text


def test_normalize_text_collapses_whitespace_before_x11_injection() -> None:
    assert normalize_text(' hello\n\tworld ') == 'hello world'



class FakeDisplay:
    def __init__(self) -> None:
        self.events = []
        self.synced = False

    def keysym_to_keycode(self, keysym: int) -> int:
        return keysym + 100

    def sync(self) -> None:
        self.synced = True


class FakeXTest:
    def fake_input(self, display, event_type: int, keycode: int) -> None:
        display.events.append((event_type, keycode))


class FakeX:
    KeyPress = 2
    KeyRelease = 3


class FakeXK:
    XK_Control_L = 10
    XK_Shift_L = 11
    XK_v = 12


def test_x11_paste_uses_control_shift_v() -> None:
    from echo_vtt.x11 import X11TextInjector

    injector = object.__new__(X11TextInjector)
    injector._X = FakeX
    injector._XK = FakeXK
    injector._xtest = FakeXTest()
    injector._display = FakeDisplay()

    injector.paste()

    assert injector._display.events == [
        (FakeX.KeyPress, 110),
        (FakeX.KeyPress, 111),
        (FakeX.KeyPress, 112),
        (FakeX.KeyRelease, 112),
        (FakeX.KeyRelease, 111),
        (FakeX.KeyRelease, 110),
    ]
    assert injector._display.synced is True
