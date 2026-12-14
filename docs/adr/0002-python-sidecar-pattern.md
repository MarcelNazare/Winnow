# ADR 0002: Python FastAPI Sidecar Pattern

## Context
The AI and media ecosystem (`faster-whisper`, `google-genai`, OpenCV, Pydantic) is mature in Python, while desktop lifecycle and OS dialogs belong in Rust.

## Decision
Run `winnow-engine` as an isolated FastAPI + Uvicorn HTTP/WebSocket sidecar on `127.0.0.1:8756`, spawned and terminated by `src-tauri/src/sidecar.rs` in production and run standalone (`WINNOW_DEV=1`) during development.

## Consequences
- The entire AI and FFmpeg pipeline is independently testable via `pytest` and `curl` without launching a GUI.
- Clear API boundary between UI (`src/lib/api.ts`, `src/lib/ws.ts`) and engine (`engine/winnow_engine/api/`).
