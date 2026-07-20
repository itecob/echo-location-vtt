from __future__ import annotations

from enum import Enum
from typing import Protocol


class DictationState(Enum):
    IDLE = "idle"
    RECORDING = "recording"
    TRANSCRIBING = "transcribing"


class Recording(Protocol):
    def stop_and_transcribe(self) -> str: ...


class Recorder(Protocol):
    def start_recording(self) -> Recording: ...


class TextInjector(Protocol):
    def type_text(self, text: str) -> None: ...


class TranscriptSink(Protocol):
    def add(self, text: str) -> object: ...


class DictationController:
    def __init__(self, recorder: Recorder, injector: TextInjector, store: TranscriptSink) -> None:
        self.recorder = recorder
        self.injector = injector
        self.store = store
        self.state = DictationState.IDLE
        self._recording: Recording | None = None

    def toggle(self) -> DictationState:
        if self.state is DictationState.IDLE:
            self._recording = self.recorder.start_recording()
            self.state = DictationState.RECORDING
            return self.state
        if self.state is DictationState.RECORDING:
            self.state = DictationState.TRANSCRIBING
            recording = self._recording
            self._recording = None
            try:
                if recording is None:
                    raise RuntimeError("Recording state has no recording session.")
                text = " ".join(recording.stop_and_transcribe().split())
                if text:
                    self.store.add(text)
                    self.injector.type_text(text)
            finally:
                self.state = DictationState.IDLE
        return self.state
