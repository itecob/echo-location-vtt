from pathlib import Path


def test_start_launcher_detaches_and_uses_project_directory() -> None:
    script = Path("scripts/start-echo-location-vtt.sh").read_text(encoding="utf-8")

    assert "cd """ in script
    assert "setsid" in script


def test_restart_launcher_detaches_and_uses_project_directory() -> None:
    script = Path("scripts/restart-echo-location-vtt.sh").read_text(encoding="utf-8")

    assert "cd """ in script
    assert "setsid" in script
