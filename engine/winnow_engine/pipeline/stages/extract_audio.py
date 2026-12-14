from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from winnow_engine.config import settings
from winnow_engine.ffmpeg.commands import build_extract_audio_cmd
from winnow_engine.ffmpeg.runner import run_ffmpeg


def run_extract_audio(
    source_path: str | Path,
    project_id: str,
    *,
    duration_ms: int = 0,
    on_progress: Callable[[float], None] | None = None,
) -> Path:
    proj_dir = settings.projects_dir / project_id
    proj_dir.mkdir(parents=True, exist_ok=True)
    wav_path = proj_dir / "audio.wav"
    cmd = build_extract_audio_cmd(source_path, wav_path)
    run_ffmpeg(cmd, duration_ms=duration_ms, on_progress=on_progress)
    return wav_path
