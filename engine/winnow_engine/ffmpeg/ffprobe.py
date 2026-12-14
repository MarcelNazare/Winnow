from __future__ import annotations

import json
import subprocess
from pathlib import Path

from winnow_engine.config import settings
from winnow_engine.models.schemas import MediaInfo


def _parse_fps(rate_str: str | None) -> float:
    if not rate_str or rate_str == "0/0":
        return 30.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        try:
            d = float(den)
            return round(float(num) / d, 3) if d else 30.0
        except ValueError:
            return 30.0
    try:
        return round(float(rate_str), 3)
    except ValueError:
        return 30.0


def probe_media(source_path: str | Path, ffprobe_bin: str | None = None) -> MediaInfo:
    path = Path(source_path)
    if not path.exists():
        raise FileNotFoundError(f"Media file not found: {path}")

    cmd = [
        ffprobe_bin or settings.ffprobe,
        "-v",
        "quiet",
        "-print_format",
        "json",
        "-show_format",
        "-show_streams",
        str(path),
    ]
    proc = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if proc.returncode != 0:
        raise RuntimeError(f"ffprobe failed ({proc.returncode}): {proc.stderr.strip()}")

    data = json.loads(proc.stdout or "{}")
    fmt = data.get("format", {})
    streams = data.get("streams", [])

    video_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)

    duration_sec = float(fmt.get("duration") or (video_stream or {}).get("duration") or 0.0)
    duration_ms = max(0, int(round(duration_sec * 1000)))
    width = int((video_stream or {}).get("width") or 1920)
    height = int((video_stream or {}).get("height") or 1080)
    fps = _parse_fps((video_stream or {}).get("r_frame_rate") or (video_stream or {}).get("avg_frame_rate"))

    return MediaInfo(
        duration_ms=duration_ms,
        width=width,
        height=height,
        fps=fps,
        video_codec=str((video_stream or {}).get("codec_name") or ""),
        audio_codec=str((audio_stream or {}).get("codec_name") or ""),
        has_audio=audio_stream is not None,
        file_size_bytes=path.stat().st_size,
    )
