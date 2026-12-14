# Winnow Engine API Reference

Base URL: `http://127.0.0.1:8756/api`

## Health & Version

- `GET /api/health` — Returns engine status, version, uptime, Python version, platform, resolved FFmpeg path, and `data_dir`.
- `GET /api/version` — Returns `{ "version": "0.1.0" }`.

## Settings

- `GET /api/settings` — Returns `SettingsResponse` (`settings`, `gemini_key_configured`, `openai_key_configured`) with API keys masked.
- `PUT /api/settings` — Updates user settings (`gemini_api_key`, `gemini_model`, `openai_api_key`, `llm_base_url`, `llm_provider`, `whisper_model`, `whisper_device`, `whisper_compute_type`, `target_clip_count`, `min_clip_seconds`, `max_clip_seconds`, `default_export_dir`, `brand_kit`). Masked values (`••••...`) preserve existing keys.

## Projects & Media

- `POST /api/probe` — Body: `{ "path": "<file>" }`. Returns `MediaInfo`.
- `GET /api/projects` — Lists all saved projects ordered by newest first, with `clip_count` and `rendered_count`.
- `POST /api/projects` — Body: `{ "source_path": "<path>", "name": "<optional>" }`. Probes file and creates project.
- `POST /api/projects/upload` — `multipart/form-data` (`file`). Stores uploaded file inside `WINNOW_DATA_DIR/projects/{id}/`, probes it, and creates project.
- `GET /api/projects/{project_id}` — Returns `ProjectDetail` including `transcript` and ordered `clips`.
- `DELETE /api/projects/{project_id}` — Deletes project from SQLite and removes project artifacts on disk.
- `GET /api/media/stream?path=<encoded_path>` — HTTP `200`/`206` Range-capable media streaming endpoint used by the studio `<video>` player.

## Pipeline & Transcription

- `POST /api/projects/{project_id}/process` — Starts background pipeline job (probe → extract audio → local Whisper transcribe → AI clip selection → face framing). Optional body: `{ "force_transcribe": false, "force_select": false, "target_clips": 10 }`. Returns `JobResponse`.
- `GET /api/projects/{project_id}/transcript` — Returns stored `Transcript` with segments and `WordTimestamp` list.

## Clips

- `POST /api/projects/{project_id}/select` — Re-runs AI clip selection & face framing on an already-transcribed project. Returns `JobResponse`.
- `PATCH /api/clips/{clip_id}` — Updates `title`, `hook`, `reason`, `cta`, `start_ms`, `end_ms`, `crop_mode`, `crop_x`, or `caption_style`. Modifying timing, framing, or caption style resets `status` to `"pending"`.
- `DELETE /api/clips/{clip_id}` — Deletes clip from SQLite.

## Rendering & Export

- `POST /api/clips/{clip_id}/render` — Queues a 9:16 H.264 MP4 render with burned-in `.ass` captions. Returns `JobResponse`.
- `POST /api/projects/{project_id}/render-all` — Queues batch rendering of all non-rendered clips for the project. Returns `JobResponse`.
- `GET /api/clips/{clip_id}/download` — Downloads the rendered MP4 (`Content-Disposition: attachment`).
- `POST /api/projects/{project_id}/export` — Body: `{ "export_dir": "...", "clip_ids": [...], "include_linkedin_txt": true, "include_srt": false }`. Copies rendered MP4s and optional LinkedIn hook/CTA text + SRT sidecars into `<export_dir>/<project-slug>/`.
- `GET /api/jobs/{job_id}` — Returns current `JobEvent` snapshot.

## WebSocket Events

- `WS /api/ws/jobs` — Streams JSON `JobEvent` messages:
  ```json
  {
    "type": "job_started | job_progress | job_completed | job_failed",
    "job_id": "abc123",
    "project_id": "proj123",
    "kind": "process_project | render_clip | render_all",
    "status": "queued | running | completed | failed",
    "stage": "transcribing",
    "progress": 0.42,
    "message": "Transcribed 120s / 300s",
    "error": null,
    "clip_id": null
  }
  ```
