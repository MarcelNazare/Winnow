from __future__ import annotations

from pathlib import Path

from winnow_engine.ffmpeg.ffprobe import probe_media
from winnow_engine.models.schemas import MediaInfo


def run_probe(source_path: str | Path) -> MediaInfo:
    return probe_media(source_path)
