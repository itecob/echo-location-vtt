# Echo Location VTT

A lightweight, local Linux/X11 dictation app for developer productivity. Press a global hotkey to record, press it again to transcribe locally on CPU, and insert the result into the focused X11 application.

## Project origin

This project started on **July 19, 2026 at 20:07:04 EDT (UTC-04:00)**. That timestamp is the creation time of the earliest non-generated project artifact: `docs/socratic-forge/specs/2026-07-19-echo-location-vtt-mvp-design.md`.

It was created for OpenAI Build Week with Codex CLI/TUI using GPT-5.6 Terra. Codex accelerated implementation of the Python desktop application, audio/transcription pipeline, X11 integration, persistence, and tests. Product decisions remained human-directed: the app prioritizes a local CPU workflow, a compact Faster-Whisper model, X11-focused text insertion, and local-only transcript history.

## What it does

- Records microphone audio from a global Ctrl+Space hotkey on Linux/X11.
- Transcribes locally with Faster-Whisper using the CPU INT8 configuration and the Systran/faster-whisper-base model.
- Places each complete transcription on the clipboard, retains it there for reliable delayed delivery, and sends one Ctrl+Shift+V to the focused X11 application.
- Stores transcript text and timestamps locally in SQLite for later copying.
- Uses a system-tray workflow with recording and transcription state indicators.

## Scope and privacy

Echo Location VTT is currently an Ubuntu/Linux X11 MVP. Audio is recorded into a temporary WAV file and removed after transcription. During insertion, the app places the latest transcription on the system clipboard and retains it there so delayed clipboard requests from target applications can complete. Transcript text is stored locally under `~/.local/share/echo-location-vtt/history.sqlite3`. No audio or credentials are committed to this repository.

Wayland support, cloud transcription, always-listening behavior, cross-platform support, configurable hotkeys, target-specific paste failure handling, and complete packaging are not yet supported.

## Requirements

- Linux desktop session running X11
- Python 3.10 or newer
- ALSA `arecord` from the `alsa-utils` package
- An X server with the XTEST extension
- The Faster-Whisper model available locally; the application deliberately uses local-files-only model loading

## Install

```bash
python3 -m venv .venv
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install -e .
```

Install `alsa-utils` with your distribution package manager if `arecord` is unavailable. Ensure the configured Faster-Whisper model is present in the local model cache before launching.

## Run

Run from the repository root so Python can import the local package:

```bash
.venv/bin/python -c "from echo_vtt.integrated_runtime import main; raise SystemExit(main())"
```

The tray icon should appear. Focus an X11 text application, press Ctrl+Space to start recording, then press Ctrl+Space again to transcribe and insert the result.

## Test

```bash
.venv/bin/python -m pytest -q
```

## Current limitations

The MVP has focused automated tests, but desktop behavior must be verified interactively on the intended Linux/X11 machine. The current insertion path is one full clipboard paste, avoiding keyboard-layout limits for long, punctuation-rich, and Unicode text. Interactive Linux/X11 validation remains required because a particular target application may reject paste. The transcript remains in local history and the controller returns to idle if insertion fails.

## OpenAI Build Week submission evidence

The Devpost submission will include:

- a public demonstration video under three minutes showing the working app and how Codex and GPT-5.6 were used;
- the required Codex /feedback Session ID for the project thread where the core functionality was built;
- this public repository and its dated commit history; and
- judge testing instructions and any required access details.

These submission assets are not complete merely by being listed here. This README distinguishes current project facts from the remaining submission work.

## License

Released under the [MIT License](LICENSE).
