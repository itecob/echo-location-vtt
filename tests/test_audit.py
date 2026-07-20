from pathlib import Path

from echo_vtt.audit import AuditStore


def test_successful_transcript_creates_timestamped_file_and_event(tmp_path: Path) -> None:
    audit = AuditStore(tmp_path)

    artifact = audit.record_transcript('hello world')

    assert artifact.path.exists()
    assert artifact.path.read_text(encoding='utf-8') == 'hello world\n'
    assert 'transcript.saved' in audit.events_path.read_text(encoding='utf-8')


def test_error_remains_unresolved_until_explicitly_resolved(tmp_path: Path) -> None:
    audit = AuditStore(tmp_path)
    error = audit.record_error('E_RECORDING', 'arecord returned no usable WAV')

    assert [item.code for item in audit.unresolved_errors()] == ['E_RECORDING']
    audit.resolve_error(error.id)
    assert audit.unresolved_errors() == []
