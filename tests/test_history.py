from pathlib import Path

from echo_vtt.history import TranscriptStore


def test_transcript_is_saved_newest_first_and_copyable(tmp_path: Path) -> None:
    store = TranscriptStore(tmp_path / 'history.sqlite3')

    first = store.add('first words')
    second = store.add('second words')

    assert [item.text for item in store.list()] == ['second words', 'first words']
    assert store.get(second.id).text == 'second words'
    assert store.get(first.id).text == 'first words'
