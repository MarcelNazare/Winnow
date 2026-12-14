from __future__ import annotations

from pathlib import Path

from winnow_engine.captions.ass_writer import write_ass_file
from winnow_engine.config import BrandKitConfig, settings
from winnow_engine.models.clip import Clip
from winnow_engine.models.transcript import Transcript


def run_generate_captions(
    clip: Clip,
    transcript: Transcript,
    *,
    brand_kit: BrandKitConfig | None = None,
) -> Path:
    ass_path = settings.projects_dir / clip.project_id / "captions" / f"{clip.id}.ass"
    return write_ass_file(
        ass_path,
        transcript,
        clip.start_ms,
        clip.end_ms,
        style_name=clip.caption_style,
        brand_kit=brand_kit,
    )
