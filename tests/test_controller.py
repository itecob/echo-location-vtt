from dataclasses import dataclass

from echo_vtt.controller import DictationController, DictationState


@dataclass
class FakeRecording:
    text: str
    stopped: bool = False

    def stop_and_transcribe(self) -> str:
        self.stopped = True
        return self.text


class FakeRecorder:
    def __init__(self, recording: FakeRecording) -> None:
        self.recording = recording

    def start_recording(self) -> FakeRecording:
        return self.recording


class FakeInjector:
    def __init__(self) -> None:
        self.typed: list[str] = []

    def type_text(self, text: str) -> None:
        self.typed.append(text)


class FakeStore:
    def __init__(self) -> None:
        self.saved: list[str] = []

    def add(self, text: str) -> None:
        self.saved.append(text)


def test_toggle_records_then_transcribes_injects_and_saves() -> None:
    recording = FakeRecording('  hello\nworld  ')
    injector = FakeInjector()
    store = FakeStore()
    controller = DictationController(FakeRecorder(recording), injector, store)

    assert controller.toggle() is DictationState.RECORDING
    assert controller.toggle() is DictationState.IDLE
    assert recording.stopped is True
    assert injector.typed == ['hello world']
    assert store.saved == ['hello world']


class FailingInjector:
    def type_text(self, text: str) -> None:
        raise RuntimeError("injection failed")


def test_injection_failure_returns_controller_to_idle_and_next_toggle_records() -> None:
    recording = FakeRecording("long transcription with % and unicode ✓")
    store = FakeStore()
    controller = DictationController(FakeRecorder(recording), FailingInjector(), store)

    assert controller.toggle() is DictationState.RECORDING
    try:
        controller.toggle()
    except RuntimeError as exc:
        assert str(exc) == "injection failed"
    else:
        raise AssertionError("expected injection failure")

    assert store.saved == ["long transcription with % and unicode ✓"]
    assert controller.state is DictationState.IDLE
    assert controller.toggle() is DictationState.RECORDING
