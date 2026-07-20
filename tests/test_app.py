from echo_vtt.app import MainThreadTextInjector


def test_diagnostic_callback_does_not_shadow_qobject_event_method() -> None:
    injector = MainThreadTextInjector(object())

    assert callable(injector.event)
    assert callable(injector.audit_event)
