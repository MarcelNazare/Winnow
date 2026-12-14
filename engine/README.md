# Winnow Engine

Standalone FastAPI + AI + FFmpeg sidecar for Winnow.

## Setup & Run

```bash
cd engine
uv sync --extra dev
uv run python -m winnow_engine
```

The engine listens on `http://127.0.0.1:8756` (configurable via `SIDECAR_PORT` or `WINNOW_ENGINE_PORT`).

## Tests & Linting

```bash
uv run pytest -v
uv run ruff check winnow_engine tests
```

## Key Modules

- `winnow_engine/app.py` — FastAPI app factory, CORS, lifespan initialization
- `winnow_engine/db.py` — SQLite persistence (`projects`, `transcripts`, `clips`, `jobs`)
- `winnow_engine/pipeline/` — Background `PipelineOrchestrator` and processing stages
- `winnow_engine/providers/` — `faster-whisper`, Google Gemini (`google-genai`), OpenAI-compatible LLM, OpenCV face detection
- `winnow_engine/captions/` — Word-highlighted `.ass` and `.srt` generators
- `winnow_engine/ffmpeg/` — `ffprobe`, command builders, and progress-streaming runner
