from pathlib import Path
from unittest.mock import patch

from echo_vtt.voice import VoiceInputConfig, VoiceInputService


class FakeTranscriber:
    def transcribe_file(self, audio_path: Path) -> str:
        return 'captured text'


class FakeProcess:
    returncode = None

    def poll(self):
        return self.returncode

    def send_signal(self, _signal):
        self.returncode = 1

    def communicate(self, timeout=None):
        return ('', '')


def test_voice_service_records_16khz_mono_wav_and_transcribes() -> None:
    calls = []

    def fake_popen(command, **_kwargs):
        calls.append(command)
        Path(command[-1]).write_bytes(b'RIFF' + (b'0' * 128))
        return FakeProcess()

    service = VoiceInputService(VoiceInputConfig(), transcriber=FakeTranscriber())
    with patch('echo_vtt.voice.shutil.which', return_value='/usr/bin/arecord'):
        with patch('echo_vtt.voice.subprocess.Popen', side_effect=fake_popen):
            recording = service.start_recording()
            assert recording.stop_and_transcribe() == 'captured text'

    assert calls[0][:8] == ['/usr/bin/arecord', '-q', '-f', 'S16_LE', '-r', '16000', '-c', '1']
