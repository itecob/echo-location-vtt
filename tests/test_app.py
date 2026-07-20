from echo_vtt.app import MainThreadTextInjector


def test_diagnostic_callback_does_not_shadow_qobject_event_method() -> None:
    injector = MainThreadTextInjector(object())

    assert callable(injector.event)
    assert callable(injector.audit_event)


class FakeApplication:
    def __init__(self) -> None:
        self.quit_on_last_window_closed = None

    def setQuitOnLastWindowClosed(self, value: bool) -> None:
        self.quit_on_last_window_closed = value


def test_tray_lifecycle_does_not_quit_when_history_window_closes() -> None:
    from echo_vtt.app import configure_tray_application_lifecycle

    qt = FakeApplication()
    configure_tray_application_lifecycle(qt)

    assert qt.quit_on_last_window_closed is False
