from __future__ import annotations

import re
from pathlib import Path


def sanitize_filename(name: str, max_len: int = 64) -> str:
    """Sanitize a string into a safe cross-platform filename stem."""
    cleaned = re.sub(r'[<>:"/\\|?*\x00-\x1f]+', "", name).strip()
    cleaned = re.sub(r"\s+", "-", cleaned)
    cleaned = cleaned.strip(".-")
    if not cleaned:
        return "clip"
    return cleaned[:max_len].rstrip(".-")


def escape_ffmpeg_filter_path(path: Path | str) -> str:
    """Escape a file path for FFmpeg's libass/subtitles filter on Windows and POSIX."""
    s = str(path).replace("\\", "/")
    # Escape colons (e.g. C:/...) and single quotes for FFmpeg filtergraph
    s = s.replace(":", "\\:")
    s = s.replace("'", "\\'")
    return s
