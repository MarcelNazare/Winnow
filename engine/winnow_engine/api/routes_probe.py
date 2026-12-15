from __future__ import annotations

import mimetypes
import os
import shutil
import uuid
from pathlib import Path
from typing import Iterator

from fastapi import APIRouter, File, HTTPException, Query, Request, UploadFile
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from winnow_engine.config import settings
from winnow_engine.db import get_db
from winnow_engine.ffmpeg.ffprobe import probe_media
from winnow_engine.models.schemas import (
    CreateProjectRequest,
    MediaInfo,
    Project,
    ProjectDetail,
    SettingsResponse,
    SettingsUpdateRequest,
)
from winnow_engine.utils.paths import sanitize_filename

router = APIRouter(tags=["projects"])


class ProbeRequest(BaseModel):
    path: str


def _is_allowed_media_path(resolved_path: Path) -> bool:
    allowed_roots = [
        settings.projects_dir.resolve(),
        settings.data_dir.resolve(),
    ]
    if any(resolved_path.is_relative_to(root) for root in allowed_roots):
        return True

    db = get_db()
    for project in db.list_projects():
        if project.source_path and Path(project.source_path).resolve() == resolved_path:
            return True
        for clip in db.list_clips(project.id):
            if clip.output_path and Path(clip.output_path).resolve() == resolved_path:
                return True

    return False


@router.post("/probe", response_model=MediaInfo)
def probe_file(req: ProbeRequest) -> MediaInfo:
    try:
        return probe_media(req.path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/projects", response_model=list[Project])
def list_projects() -> list[Project]:
    return get_db().list_projects()


@router.post("/projects", response_model=Project)
def create_project(req: CreateProjectRequest) -> Project:
    src = Path(req.source_path)
    if not src.exists():
        raise HTTPException(status_code=404, detail=f"Video file not found: {src}")
    try:
        media = probe_media(src)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not probe video: {exc}") from exc

    project = Project(
        id=uuid.uuid4().hex[:12],
        name=(req.name or src.stem).strip() or "Untitled Episode",
        source_path=str(src.resolve()),
        status="probed",
        media=media,
    )
    return get_db().create_project(project)


@router.post("/projects/upload", response_model=Project)
def upload_project(file: UploadFile = File(...)) -> Project:
    settings.ensure_dirs()
    project_id = uuid.uuid4().hex[:12]
    proj_dir = settings.projects_dir / project_id
    proj_dir.mkdir(parents=True, exist_ok=True)
    orig_name = file.filename or "episode.mp4"
    ext = Path(orig_name).suffix or ".mp4"
    dest = proj_dir / f"{sanitize_filename(Path(orig_name).stem)}{ext}"
    with dest.open("wb") as out:
        shutil.copyfileobj(file.file, out)

    try:
        media = probe_media(dest)
    except Exception as exc:
        shutil.rmtree(proj_dir, ignore_errors=True)
        raise HTTPException(status_code=400, detail=f"Could not probe uploaded video: {exc}") from exc

    project = Project(
        id=project_id,
        name=Path(orig_name).stem or "Uploaded Episode",
        source_path=str(dest.resolve()),
        status="probed",
        media=media,
    )
    return get_db().create_project(project)


@router.get("/projects/{project_id}", response_model=ProjectDetail)
def get_project(project_id: str) -> ProjectDetail:
    detail = get_db().get_project_detail(project_id)
    if not detail:
        raise HTTPException(status_code=404, detail="Project not found")
    return detail


@router.delete("/projects/{project_id}")
def delete_project(project_id: str) -> dict[str, bool]:
    deleted = get_db().delete_project(project_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Project not found")
    proj_dir = settings.projects_dir / project_id
    if proj_dir.exists():
        shutil.rmtree(proj_dir, ignore_errors=True)
    return {"deleted": True}


@router.get("/settings", response_model=SettingsResponse)
def get_settings() -> SettingsResponse:
    us = settings.load_user_settings()
    gemini_ok = bool(us.gemini_api_key and not us.gemini_api_key.startswith("AIza...your-key"))
    openai_ok = bool(us.openai_api_key)
    # Return masked keys for UI display
    masked = us.model_copy(
        update={
            "gemini_api_key": ("••••" + us.gemini_api_key[-4:]) if gemini_ok else "",
            "openai_api_key": ("••••" + us.openai_api_key[-4:]) if openai_ok else "",
        }
    )
    return SettingsResponse(
        settings=masked,
        gemini_key_configured=gemini_ok,
        openai_key_configured=openai_ok,
    )


@router.put("/settings", response_model=SettingsResponse)
def update_settings(req: SettingsUpdateRequest) -> SettingsResponse:
    current = settings.load_user_settings()
    data = current.model_dump()
    patch = req.model_dump(exclude_none=True)
    for k, v in patch.items():
        if k in ("gemini_api_key", "openai_api_key") and isinstance(v, str) and v.startswith("••••"):
            # Unchanged masked value from UI
            continue
        data[k] = v
    updated = settings.save_user_settings(type(current).model_validate(data))
    gemini_ok = bool(updated.gemini_api_key and not updated.gemini_api_key.startswith("AIza...your-key"))
    openai_ok = bool(updated.openai_api_key)
    masked = updated.model_copy(
        update={
            "gemini_api_key": ("••••" + updated.gemini_api_key[-4:]) if gemini_ok else "",
            "openai_api_key": ("••••" + updated.openai_api_key[-4:]) if openai_ok else "",
        }
    )
    return SettingsResponse(
        settings=masked,
        gemini_key_configured=gemini_ok,
        openai_key_configured=openai_ok,
    )


def _iter_file_range(path: Path, start: int, end: int, chunk_size: int = 256 * 1024) -> Iterator[bytes]:
    with path.open("rb") as f:
        f.seek(start)
        remaining = end - start + 1
        while remaining > 0:
            chunk = f.read(min(chunk_size, remaining))
            if not chunk:
                break
            remaining -= len(chunk)
            yield chunk


@router.get("/media/stream")
def stream_media(request: Request, path: str = Query(...)):
    file_path = Path(path).resolve()
    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="Media file not found")
    if not _is_allowed_media_path(file_path):
        raise HTTPException(status_code=403, detail="Access to requested media path is not allowed")

    file_size = os.path.getsize(file_path)
    mime_type, _ = mimetypes.guess_type(str(file_path))
    media_type = mime_type or "video/mp4"

    range_header = request.headers.get("range")
    if range_header and range_header.startswith("bytes="):
        byte_range = range_header.replace("bytes=", "").split(",")[0].strip()
        start_str, end_str = byte_range.split("-", 1)
        start = int(start_str) if start_str else 0
        end = int(end_str) if end_str else file_size - 1
        end = min(end, file_size - 1)
        if start > end or start >= file_size:
            raise HTTPException(status_code=416, detail="Requested range not satisfiable")
        content_length = end - start + 1
        headers = {
            "Content-Range": f"bytes {start}-{end}/{file_size}",
            "Accept-Ranges": "bytes",
            "Content-Length": str(content_length),
        }
        return StreamingResponse(
            _iter_file_range(file_path, start, end),
            status_code=206,
            media_type=media_type,
            headers=headers,
        )

    headers = {
        "Accept-Ranges": "bytes",
        "Content-Length": str(file_size),
    }
    return StreamingResponse(
        _iter_file_range(file_path, 0, file_size - 1),
        status_code=200,
        media_type=media_type,
        headers=headers,
    )
