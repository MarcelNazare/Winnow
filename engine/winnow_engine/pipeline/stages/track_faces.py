from __future__ import annotations

from pathlib import Path

from winnow_engine.providers.face.opencv_face_provider import detect_face_center_x


def run_track_faces(
    source_path: str | Path,
    start_ms: int,
    end_ms: int,
) -> float:
    return detect_face_center_x(source_path, start_ms, end_ms)
