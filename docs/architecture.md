# Winnow Architecture

Winnow separates OS integration, media/AI processing, and UI into three independent processes:

```
┌──────────────────────────────────────────────────────────┐
│  src-tauri/ (Rust · Tauri v2)                            │
│  - Spawns & supervises `winnow-engine` in production     │
│  - Skips spawning when WINNOW_DEV=1                      │
│  - Provides native file/folder dialogs & folder reveal   │
└──────────────────────────┬───────────────────────────────┘
                           │ HTTP + WebSocket (127.0.0.1:8756)
┌──────────────────────────▼───────────────────────────────┐
│  engine/ (Python 3.11+ · FastAPI · Uvicorn)              │
│  - Media probing (ffprobe) & audio extraction (ffmpeg)   │
│  - Local transcription (faster-whisper, word timestamps) │
│  - AI clip selection (Gemini / OpenAI-compatible)        │
│  - Boundary snapping & OpenCV face-aware framing         │
│  - ASS/SRT caption generation & FFmpeg 9:16 rendering    │
│  - SQLite persistence (~/.winnow/winnow.db)              │
└──────────────────────────┬───────────────────────────────┘
                           │ REST + WS + HTTP Range stream
┌──────────────────────────▼───────────────────────────────┐
│  src/ (React 18 · Vite · TypeScript · Tailwind)          │
│  - Polls /api/health every 1.5s                          │
│  - Subscribes to /api/ws/jobs for live stage progress    │
│  - Video preview via /api/media/stream                   │
└──────────────────────────────────────────────────────────┘
```

## Processing Pipeline

When the user clicks **Transcribe & Find Moments** (`POST /api/projects/{id}/process`), `PipelineOrchestrator` runs the following stages in a background worker thread and broadcasts progress over `/api/ws/jobs`:

1. **Probe (`stages/probe.py`)**: Reads duration, dimensions, FPS, codecs, and audio presence via `ffprobe`.
2. **Extract Audio (`stages/extract_audio.py`)**: Converts source audio to 16 kHz mono PCM WAV (`~/.winnow/projects/{id}/audio.wav`) with live progress from FFmpeg `-progress pipe:1`.
3. **Transcribe (`stages/transcribe.py`)**: Runs `faster-whisper` locally with `word_timestamps=True` and VAD filtering. Persists segments and word timestamps in SQLite `transcripts`.
4. **Select Authority Moments (`stages/select_clips.py`)**: Sends the timestamped transcript to Gemini (or configured OpenAI-compatible/local LLM) using `prompts/clip_selection_v1.txt` and validates structured Pydantic `ClipSelectionOutput`.
5. **Snap Boundaries (`stages/snap_bounds.py`)**: Aligns `start_ms` and `end_ms` to clean sentence starts/ends (or nearest word boundary within tolerance) so clips never begin or end mid-word.
6. **Face Framing (`stages/track_faces.py`)**: Samples frames across each clip with OpenCV Haar cascades (`opencv_face_provider.py`) and stores the median normalized horizontal speaker center `crop_x` (defaulting to `0.5` when no face is detected).

## Rendering Pipeline

When rendering a single clip (`POST /api/clips/{id}/render`) or all pending clips (`POST /api/projects/{id}/render-all`):

1. Resolves crop center X from `clip.crop_mode` (`auto` → `clip.crop_x`, `center` → `0.5`, `left` → `0.25`, `right` → `0.75`).
2. Generates a word-highlighted `.ass` subtitle file (`captions/ass_writer.py`) styled from the user's Brand Kit (`founder`, `minimal`, or `bold`).
3. Executes FFmpeg (`ffmpeg/commands.py`) to trim `[start_ms, end_ms]`, crop to 9:16, scale to `1080x1920`, burn `.ass` subtitles, and encode `libx264` (`yuv420p`) + `aac` with `+faststart`.

## Local Data Directory

By default all state lives under `~/.winnow` (override via `WINNOW_DATA_DIR`):

```
~/.winnow/
├── winnow.db              # SQLite database (projects, transcripts, clips, jobs)
├── settings.json          # Persisted user settings, API keys, Brand Kit
├── models/whisper/        # Cached faster-whisper model weights
└── projects/{project_id}/
    ├── audio.wav          # Extracted 16kHz mono WAV
    ├── captions/*.ass     # Generated ASS subtitle files
    └── renders/*.mp4      # Rendered 9:16 clips
```
