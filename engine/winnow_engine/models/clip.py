from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

CropMode = Literal["auto", "center", "left", "right"]
CaptionStyle = Literal["founder", "minimal", "bold"]
ClipStatus = Literal["pending", "rendering", "rendered", "failed"]


class ClipCandidate(BaseModel):
    title: str = Field(description="Short, punchy internal title (4-8 words)")
    hook: str = Field(description="Scroll-stopping opening hook for LinkedIn or video overlay")
    reason: str = Field(
        description="Why this moment builds B2B founder authority and drives inbound leads"
    )
    cta: str = Field(description="Suggested LinkedIn post body + call-to-action")
    score: int = Field(ge=0, le=100, description="Inbound authority potential score (0-100)")
    start_sec: float = Field(ge=0.0, description="Clip start time in seconds")
    end_sec: float = Field(ge=0.0, description="Clip end time in seconds")  # was gt=0.0


class ClipSelectionOutput(BaseModel):
    clips: list[ClipCandidate] = Field(default_factory=list)


class Clip(BaseModel):
    id: str
    project_id: str
    rank: int
    title: str
    hook: str
    reason: str
    cta: str
    score: int
    start_ms: int
    end_ms: int
    status: ClipStatus = "pending"
    crop_mode: CropMode = "auto"
    crop_x: float | None = None
    caption_style: CaptionStyle = "founder"
    output_path: str | None = None
    error: str | None = None
    created_at: str = ""
    updated_at: str = ""