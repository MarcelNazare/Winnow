from __future__ import annotations

import os
import shutil
from pathlib import Path


def _is_executable(p: Path) -> bool:
    return p.is_file() and (os.name == "nt" or os.access(p, os.X_OK))


def find_ffmpeg(explicit_path: str | None = None) -> str:
    if explicit_path:
        p = Path(explicit_path)
        if _is_executable(p):
            return str(p)
    found = shutil.which("ffmpeg")
    if found:
        return found
    return explicit_path or "ffmpeg"


def find_ffprobe(explicit_ffmpeg_path: str | None = None) -> str:
    if explicit_ffmpeg_path:
        p = Path(explicit_ffmpeg_path)
        name = "ffprobe.exe" if p.suffix.lower() == ".exe" else "ffprobe"
        candidate = p.with_name(name)
        if _is_executable(candidate):
            return str(candidate)
    found = shutil.which("ffprobe")
    if found:
        return found
    return "ffprobe"
