from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import signal
import shutil
import subprocess
import tempfile
from typing import Protocol


class VoiceInputError(RuntimeError):
    pass


class Transcriber(Protocol):
    def transcribe_file(self, audio_path: Path) -> str: ...


@dataclass(frozen=True)
class VoiceInputConfig:
    sample_rate: int = 16000
    model: str = 'Systran/faster-whisper-base'
    device: str = 'cpu'
    compute_type: str = 'int8'
    language: str | None = None
    local_files_only: bool = True


class FasterWhisperTranscriber:
    def __init__(self, config: VoiceInputConfig) -> None:
        self.config = config
        self._model = None

    def transcribe_file(self, audio_path: Path) -> str:
        if self._model is None:
            from faster_whisper import WhisperModel
            self._model = WhisperModel(
                self.config.model, device=self.config.device,
                compute_type=self.config.compute_type,
                local_files_only=self.config.local_files_only,
            )
        kwargs: dict[str, object] = {'beam_size': 1, 'vad_filter': True}
        if self.config.language:
            kwargs['language'] = self.config.language
        segments, _ = self._model.transcribe(str(audio_path), **kwargs)
        return ' '.join(segment.text.strip() for segment in segments if segment.text.strip())


class VoiceRecording:
    def __init__(self, process, audio_path: Path, temp_dir, transcriber: Transcriber) -> None:
        self.process, self.audio_path, self.temp_dir, self.transcriber = process, audio_path, temp_dir, transcriber
        self.closed = False

    def stop_and_transcribe(self) -> str:
        if self.closed:
            raise VoiceInputError('Recording has already stopped.')
        self.closed = True
        try:
            if self.process.poll() is None:
                self.process.send_signal(signal.SIGINT)
            _stdout, stderr = self.process.communicate(timeout=5)
            if self.process.returncode not in (0, 1, -2, 130) or not self.audio_path.exists() or self.audio_path.stat().st_size <= 44:
                raise VoiceInputError(f'Recording produced no usable audio: {(stderr or "").strip()}')
            return self.transcriber.transcribe_file(self.audio_path)
        finally:
            self.temp_dir.cleanup()


class VoiceInputService:
    def __init__(self, config: VoiceInputConfig | None = None, transcriber: Transcriber | None = None) -> None:
        self.config = config or VoiceInputConfig()
        self.transcriber = transcriber or FasterWhisperTranscriber(self.config)

    def start_recording(self) -> VoiceRecording:
        arecord = shutil.which('arecord')
        if arecord is None:
            raise VoiceInputError('arecord is not installed; install alsa-utils.')
        temp_dir = tempfile.TemporaryDirectory(prefix='echo-location-vtt-')
        audio_path = Path(temp_dir.name) / 'voice.wav'
        command = [arecord, '-q', '-f', 'S16_LE', '-r', str(self.config.sample_rate), '-c', '1', str(audio_path)]
        try:
            process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        except OSError:
            temp_dir.cleanup()
            raise
        return VoiceRecording(process, audio_path, temp_dir, self.transcriber)
