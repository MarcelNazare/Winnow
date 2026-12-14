from __future__ import annotations

import threading
from collections.abc import Callable
from pathlib import Path

from winnow_engine.config import settings
from winnow_engine.models.transcript import Transcript, TranscriptSegment, WordTimestamp

_MODEL_LOCK = threading.Lock()
_MODEL_CACHE: dict[tuple[str, str, str], object] = {}


def _get_whisper_model(model_size: str, device: str, compute_type: str):
    from faster_whisper import WhisperModel

    key = (model_size, device, compute_type)
    with _MODEL_LOCK:
        if key not in _MODEL_CACHE:
            settings.ensure_dirs()
            _MODEL_CACHE[key] = WhisperModel(
                model_size,
                device=device,
                compute_type=compute_type,
                download_root=str(settings.models_dir / "whisper"),
            )
        return _MODEL_CACHE[key]


def transcribe_audio(
    audio_path: str | Path,
    *,
    project_id: str,
    duration_ms: int,
    model_size: str = "base",
    device: str = "cpu",
    compute_type: str = "int8",
    on_progress: Callable[[float, str], None] | None = None,
) -> Transcript:
    """Transcribe a 16kHz WAV file locally with faster-whisper and word-level timestamps."""
    model = _get_whisper_model(model_size, device, compute_type)
    segments_iter, info = model.transcribe(
        str(audio_path),
        word_timestamps=True,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 400},
    )

    total_sec = max(1.0, (duration_ms / 1000.0) if duration_ms > 0 else float(getattr(info, "duration", 1.0) or 1.0))
    segments: list[TranscriptSegment] = []

    for idx, seg in enumerate(segments_iter):
        words: list[WordTimestamp] = []
        if seg.words:
            for w in seg.words:
                txt = (w.word or "").strip()
                if not txt:
                    continue
                words.append(
                    WordTimestamp(
                        word=txt,
                        start_ms=max(0, int(round(w.start * 1000))),
                        end_ms=max(0, int(round(w.end * 1000))),
                        probability=float(getattr(w, "probability", 1.0) or 1.0),
                    )
                )

        seg_start_ms = max(0, int(round(seg.start * 1000)))
        seg_end_ms = max(seg_start_ms + 50, int(round(seg.end * 1000)))
        segments.append(
            TranscriptSegment(
                id=idx,
                start_ms=seg_start_ms,
                end_ms=seg_end_ms,
                text=(seg.text or "").strip(),
                words=words,
            )
        )
        if on_progress is not None:
            pct = min(0.99, max(0.0, float(seg.end) / total_sec))
            on_progress(pct, f"Transcribed {int(seg.end)}s / {int(total_sec)}s")

    if on_progress is not None:
        on_progress(1.0, "Transcription complete")

    return Transcript(
        project_id=project_id,
        language=str(getattr(info, "language", "en") or "en"),
        duration_ms=duration_ms or int(round(total_sec * 1000)),
        segments=segments,
    )
