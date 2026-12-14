from __future__ import annotations

from collections.abc import Callable
from pathlib import Path

from winnow_engine.config import BrandKitConfig, settings
from winnow_engine.ffmpeg.commands import build_render_clip_cmd
from winnow_engine.ffmpeg.runner import run_ffmpeg
from winnow_engine.models.clip import Clip
from winnow_engine.models.schemas import MediaInfo
from winnow_engine.models.transcript import Transcript
from winnow_engine.pipeline.stages.captions import run_generate_captions
from winnow_engine.pipeline.stages.track_faces import run_track_faces
from winnow_engine.utils.paths import sanitize_filename


def resolve_crop_center_x(clip: Clip, source_path: str | Path) -> float:
    if clip.crop_mode == "left":
        return 0.25
    if clip.crop_mode == "right":
        return 0.75
    if clip.crop_mode == "center":
        return 0.5
    # "auto": use cached face center or detect now
    if clip.crop_x is not None:
        return clip.crop_x
    return run_track_faces(source_path, clip.start_ms, clip.end_ms)


def run_render_clip(
    clip: Clip,
    *,
    source_path: str | Path,
    media: MediaInfo,
    transcript: Transcript | None,
    brand_kit: BrandKitConfig | None = None,
    on_progress: Callable[[float], None] | None = None,
) -> tuple[Path, float]:
    crop_x = resolve_crop_center_x(clip, source_path)

    ass_path: Path | None = None
    if transcript is not None and transcript.segments:
        ass_path = run_generate_captions(clip, transcript, brand_kit=brand_kit)

    renders_dir = settings.projects_dir / clip.project_id / "renders"
    renders_dir.mkdir(parents=True, exist_ok=True)
    slug = sanitize_filename(clip.title)
    output_path = renders_dir / f"rank-{clip.rank:02d}-{slug}-{clip.id[:6]}.mp4"

    duration_ms = max(100, clip.end_ms - clip.start_ms)
    cmd = build_render_clip_cmd(
        source_path,
        output_path,
        start_ms=clip.start_ms,
        end_ms=clip.end_ms,
        src_width=media.width,
        src_height=media.height,
        crop_center_x=crop_x,
        ass_path=ass_path,
        has_audio=media.has_audio,
    )
    run_ffmpeg(cmd, duration_ms=duration_ms, on_progress=on_progress)
    return output_path, crop_x
