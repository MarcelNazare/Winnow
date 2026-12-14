from __future__ import annotations

import uuid

from winnow_engine.config import UserSettings
from winnow_engine.models.clip import Clip
from winnow_engine.models.transcript import Transcript
from winnow_engine.pipeline.stages.snap_bounds import snap_clip_bounds
from winnow_engine.providers.llm.gemini_provider import select_clips_with_gemini
from winnow_engine.providers.llm.openai_compat_provider import select_clips_openai_compatible


def run_select_clips(
    transcript: Transcript,
    *,
    project_id: str,
    user_settings: UserSettings,
    target_clips: int | None = None,
) -> list[Clip]:
    count = target_clips or user_settings.target_clip_count

    if user_settings.llm_provider == "openai_compatible":
        output = select_clips_openai_compatible(
            transcript,
            api_key=user_settings.openai_api_key,
            base_url=user_settings.llm_base_url or "https://api.openai.com/v1",
            model=user_settings.gemini_model or "gpt-4o-mini",
            target_clips=count,
            min_seconds=user_settings.min_clip_seconds,
            max_seconds=user_settings.max_clip_seconds,
        )
    else:
        output = select_clips_with_gemini(
            transcript,
            api_key=user_settings.gemini_api_key,
            model=user_settings.gemini_model,
            target_clips=count,
            min_seconds=user_settings.min_clip_seconds,
            max_seconds=user_settings.max_clip_seconds,
        )

    # Sort by authority score descending
    sorted_candidates = sorted(output.clips, key=lambda c: c.score, reverse=True)[:count]

    clips: list[Clip] = []
    for rank, cand in enumerate(sorted_candidates, start=1):
        raw_start_ms = int(round(cand.start_sec * 1000))
        raw_end_ms = int(round(cand.end_sec * 1000))
        start_ms, end_ms = snap_clip_bounds(
            transcript,
            raw_start_ms,
            raw_end_ms,
            duration_ms=transcript.duration_ms,
        )
        clips.append(
            Clip(
                id=uuid.uuid4().hex[:12],
                project_id=project_id,
                rank=rank,
                title=cand.title.strip(),
                hook=cand.hook.strip(),
                reason=cand.reason.strip(),
                cta=cand.cta.strip(),
                score=max(0, min(100, int(cand.score))),
                start_ms=start_ms,
                end_ms=end_ms,
                status="pending",
                crop_mode="auto",
                caption_style=user_settings.brand_kit.caption_style,
            )
        )
    return clips
