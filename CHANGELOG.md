# Changelog

## 0.1.0

- **Python Engine (`winnow-engine`)**:
  - FastAPI + WebSocket server (`127.0.0.1:8756`) with SQLite persistence (`projects`, `transcripts`, `clips`, `jobs`).
  - Media probing (`ffprobe`), audio extraction (`ffmpeg`), and progress-streaming runner.
  - Local `faster-whisper` transcription with word-level timestamps and VAD filtering.
  - B2B authority clip selection via Google Gemini (`google-genai` Pydantic structured output) and OpenAI-compatible/local LLM provider.
  - Sentence/word boundary snapping (`snap_bounds.py`) and OpenCV face-aware 9:16 reframing (`opencv_face_provider.py`).
  - Word-highlighted `.ass` (`founder`, `minimal`, `bold`) and `.srt` caption generation + H.264 MP4 rendering.
  - HTTP `206` Range media streaming and batch folder export (MP4 + LinkedIn hook/CTA `.txt` + optional `.srt`).
- **Tauri Shell (`src-tauri`)**:
  - Sidecar lifecycle supervision, `tauri-plugin-dialog` integration, and native `open_folder` command.
- **Studio UI (`src`)**:
  - Episode dropzone/path loader, project sidebar, live WebSocket job progress, HTML5 video player (source & rendered 9:16), searchable transcript panel, ranked clip editor, Brand Kit & API key settings, and folder export dialog.
