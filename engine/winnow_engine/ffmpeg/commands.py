from __future__ import annotations

from pathlib import Path

from winnow_engine.config import settings
from winnow_engine.utils.paths import escape_ffmpeg_filter_path
from winnow_engine.utils.timecode import ms_to_ffmpeg_time


def compute_vertical_crop_rect(
    src_width: int,
    src_height: int,
    crop_center_x: float = 0.5,
) -> tuple[int, int, int, int]:
    """Compute (crop_w, crop_h, crop_x, crop_y) for a 9:16 frame inside src_width x src_height."""
    target_ratio = 9.0 / 16.0
    src_ratio = src_width / max(1, src_height)

    if src_ratio >= target_ratio:
        crop_h = src_height - (src_height % 2)
        crop_w = int(round(crop_h * target_ratio))
        crop_w = min(src_width, crop_w - (crop_w % 2))
    else:
        crop_w = src_width - (src_width % 2)
        crop_h = int(round(crop_w / target_ratio))
        crop_h = min(src_height, crop_h - (crop_h % 2))

    cx = max(0.0, min(1.0, crop_center_x))
    center_px = cx * src_width
    x = int(round(center_px - crop_w / 2.0))
    x = max(0, min(src_width - crop_w, x))
    x -= x % 2

    y = max(0, (src_height - crop_h) // 2)
    y -= y % 2
    return crop_w, crop_h, x, y


def build_extract_audio_cmd(
    source_path: str | Path,
    output_wav: str | Path,
    ffmpeg_bin: str | None = None,
) -> list[str]:
    return [
        ffmpeg_bin or settings.ffmpeg,
        "-y",
        "-i",
        str(source_path),
        "-vn",
        "-acodec",
        "pcm_s16le",
        "-ar",
        "16000",
        "-ac",
        "1",
        "-progress",
        "pipe:1",
        "-nostats",
        str(output_wav),
    ]


def build_render_clip_cmd(
    source_path: str | Path,
    output_path: str | Path,
    *,
    start_ms: int,
    end_ms: int,
    src_width: int,
    src_height: int,
    crop_center_x: float = 0.5,
    ass_path: str | Path | None = None,
    has_audio: bool = True,
    ffmpeg_bin: str | None = None,
) -> list[str]:
    duration_ms = max(100, end_ms - start_ms)
    crop_w, crop_h, crop_x, crop_y = compute_vertical_crop_rect(
        src_width, src_height, crop_center_x=crop_center_x
    )

    vf_parts = [
        f"crop={crop_w}:{crop_h}:{crop_x}:{crop_y}",
        "scale=1080:1920:flags=lanczos",
        "setsar=1",
    ]
    if ass_path is not None:
        escaped_ass = escape_ffmpeg_filter_path(ass_path)
        vf_parts.append(f"subtitles='{escaped_ass}'")

    cmd = [
        ffmpeg_bin or settings.ffmpeg,
        "-y",
        "-ss",
        ms_to_ffmpeg_time(start_ms),
        "-t",
        ms_to_ffmpeg_time(duration_ms),
        "-i",
        str(source_path),
        "-vf",
        ",".join(vf_parts),
        "-c:v",
        "libx264",
        "-preset",
        "fast",
        "-crf",
        "20",
        "-pix_fmt",
        "yuv420p",
    ]
    if has_audio:
        cmd.extend(["-c:a", "aac", "-b:a", "160k", "-ac", "2"])
    else:
        cmd.append("-an")

    cmd.extend([
        "-movflags",
        "+faststart",
        "-progress",
        "pipe:1",
        "-nostats",
        str(output_path),
    ])
    return cmd
