from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
import json
from pathlib import Path
import uuid


@dataclass(frozen=True)
class TranscriptArtifact:
    path: Path


@dataclass(frozen=True)
class AuditError:
    id: str
    code: str
    message: str


class AuditStore:
    def __init__(self, data_dir: Path) -> None:
        self.data_dir = data_dir
        self.transcripts_dir = data_dir / 'transcripts'
        self.errors_dir = data_dir / 'errors'
        self.events_path = data_dir / 'events.jsonl'
        self.transcripts_dir.mkdir(parents=True, exist_ok=True)
        self.errors_dir.mkdir(parents=True, exist_ok=True)

    def record_transcript(self, text: str) -> TranscriptArtifact:
        stamp = datetime.now(UTC).strftime('%Y%m%dT%H%M%S_%fZ')
        path = self.transcripts_dir / f'{stamp}.txt'
        path.write_text(f'{text}\n', encoding='utf-8')
        self._event('transcript.saved', path=str(path), characters=len(text))
        return TranscriptArtifact(path)

    def record_error(self, code: str, message: str) -> AuditError:
        error = AuditError(uuid.uuid4().hex, code, message)
        path = self.errors_dir / f'{error.id}.json'
        path.write_text(json.dumps({'id': error.id, 'code': code, 'message': message, 'resolved': False}, indent=2), encoding='utf-8')
        self._event('error.recorded', id=error.id, code=code)
        return error

    def unresolved_errors(self) -> list[AuditError]:
        result = []
        for path in self.errors_dir.glob('*.json'):
            data = json.loads(path.read_text(encoding='utf-8'))
            if not data['resolved']:
                result.append(AuditError(data['id'], data['code'], data['message']))
        return result

    def resolve_error(self, error_id: str) -> None:
        path = self.errors_dir / f'{error_id}.json'
        data = json.loads(path.read_text(encoding='utf-8'))
        data['resolved'] = True
        path.write_text(json.dumps(data, indent=2), encoding='utf-8')
        self._event('error.resolved', id=error_id, code=data['code'])

    def _event(self, event: str, **fields: object) -> None:
        record = {'timestamp': datetime.now(UTC).isoformat(), 'event': event, **fields}
        with self.events_path.open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(record) + '\n')
