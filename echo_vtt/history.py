from __future__ import annotations

from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
import sqlite3


@dataclass(frozen=True)
class Transcript:
    id: int
    text: str
    created_at: str


class TranscriptStore:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path
        self._initialize()

    def add(self, text: str) -> Transcript:
        created_at = datetime.now(UTC).isoformat()
        with sqlite3.connect(self.database_path) as connection:
            cursor = connection.execute(
                'INSERT INTO transcripts (text, created_at) VALUES (?, ?)',
                (text, created_at),
            )
        return Transcript(cursor.lastrowid, text, created_at)

    def get(self, transcript_id: int) -> Transcript:
        with sqlite3.connect(self.database_path) as connection:
            row = connection.execute(
                'SELECT id, text, created_at FROM transcripts WHERE id = ?',
                (transcript_id,),
            ).fetchone()
        if row is None:
            raise KeyError(transcript_id)
        return Transcript(*row)

    def list(self) -> list[Transcript]:
        with sqlite3.connect(self.database_path) as connection:
            rows = connection.execute(
                'SELECT id, text, created_at FROM transcripts ORDER BY id DESC'
            ).fetchall()
        return [Transcript(*row) for row in rows]

    def _initialize(self) -> None:
        self.database_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.database_path) as connection:
            connection.execute(
                'CREATE TABLE IF NOT EXISTS transcripts ('
                'id INTEGER PRIMARY KEY, text TEXT NOT NULL, created_at TEXT NOT NULL)'
            )
