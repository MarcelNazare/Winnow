from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

from winnow_engine.config import BrandKitConfig, UserSettings
from winnow_engine.models.clip import CaptionStyle, Clip, CropMode
from winnow_engine.models.transcript import Transcript

ProjectStatus = Literal[
    "created",
    "probed",
    "transcribing",
    "transcribed",
    "selecting",
    "ready",
    "error",
]


class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None


class MediaInfo(BaseModel):
    duration_ms: int
    width: int
    height: int
    fps: float
    video_codec: str = ""
    audio_codec: str = ""
    has_audio: bool = True
    file_size_bytes: int = 0


class Project(BaseModel):
    id: str
    name: str
    source_path: str
    status: ProjectStatus = "created"
    media: MediaInfo | None = None
    error: str | None = None
    created_at: str = ""
    updated_at: str = ""
    clip_count: int = 0
    rendered_count: int = 0


class ProjectDetail(Project):
    transcript: Transcript | None = None
    clips: list[Clip] = Field(default_factory=list)


class CreateProjectRequest(BaseModel):
    source_path: str
    name: str | None = None


class ProcessProjectRequest(BaseModel):
    force_transcribe: bool = False
    force_select: bool = False
    target_clips: int | None = None


class UpdateClipRequest(BaseModel):
    title: str | None = None
    hook: str | None = None
    reason: str | None = None
    cta: str | None = None
    start_ms: int | None = None
    end_ms: int | None = None
    crop_mode: CropMode | None = None
    crop_x: float | None = None
    caption_style: CaptionStyle | None = None


class ExportRequest(BaseModel):
    export_dir: str
    clip_ids: list[str] | None = None
    include_linkedin_txt: bool = True
    include_srt: bool = False


class ExportResponse(BaseModel):
    export_dir: str
    exported_files: list[str]


class JobResponse(BaseModel):
    job_id: str
    project_id: str
    kind: str
    status: str


class SettingsUpdateRequest(BaseModel):
    gemini_api_key: str | None = None
    gemini_model: str | None = None
    openai_api_key: str | None = None
    llm_base_url: str | None = None
    llm_provider: Literal["gemini", "openai_compatible"] | None = None
    whisper_model: str | None = None
    whisper_device: str | None = None
    whisper_compute_type: str | None = None
    target_clip_count: int | None = None
    min_clip_seconds: int | None = None
    max_clip_seconds: int | None = None
    default_export_dir: str | None = None
    brand_kit: BrandKitConfig | None = None


class SettingsResponse(BaseModel):
    settings: UserSettings
    gemini_key_configured: bool
    openai_key_configured: bool
