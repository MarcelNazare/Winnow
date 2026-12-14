from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from winnow_engine.config import UserSettings
from winnow_engine.models.transcript import Transcript
from winnow_engine.providers.transcribe.faster_whisper_provider import transcribe_audio


def run_transcribe(
    audio_path: str | Path,
    *,
    project_id: str,
    duration_ms: int,
    user_settings: UserSettings,
    on_progress: Callable[[float, str], None] | None = None,
) -> Transcript:
    return transcribe_audio(
        audio_path,
        project_id=project_id,
        duration_ms=duration_ms,
        model_size=user_settings.whisper_model,
        device=user_settings.whisper_device,
        compute_type=user_settings.whisper_compute_type,
        on_progress=on_progress,
    )
