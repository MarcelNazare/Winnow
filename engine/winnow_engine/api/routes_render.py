from __future__ import annotations

import shutil
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from winnow_engine.captions.srt_writer import write_srt_file
from winnow_engine.db import get_db
from winnow_engine.models.schemas import ExportRequest, ExportResponse, JobResponse
from winnow_engine.pipeline.orchestrator import orchestrator
from winnow_engine.utils.paths import sanitize_filename

router = APIRouter(tags=["render"])


@router.post("/clips/{clip_id}/render", response_model=JobResponse)
def render_clip(clip_id: str) -> JobResponse:
    try:
        job = orchestrator.start_render_clip(clip_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return JobResponse(job_id=job.id, project_id=job.project_id, kind=job.kind, status=job.status)


@router.post("/projects/{project_id}/render-all", response_model=JobResponse)
def render_all(project_id: str) -> JobResponse:
    project = get_db().get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    job = orchestrator.start_render_all(project_id)
    return JobResponse(job_id=job.id, project_id=project_id, kind=job.kind, status=job.status)


@router.get("/clips/{clip_id}/download")
def download_clip(clip_id: str) -> FileResponse:
    clip = get_db().get_clip(clip_id)
    if not clip or not clip.output_path:
        raise HTTPException(status_code=404, detail="Rendered clip not found")
    p = Path(clip.output_path)
    if not p.is_file():
        raise HTTPException(status_code=404, detail="Rendered file missing on disk")
    filename = f"winnow-rank-{clip.rank:02d}-{sanitize_filename(clip.title)}.mp4"
    return FileResponse(p, media_type="video/mp4", filename=filename)


@router.post("/projects/{project_id}/export", response_model=ExportResponse)
def export_project(project_id: str, req: ExportRequest) -> ExportResponse:
    db = get_db()
    project = db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    transcript = db.get_transcript(project_id)
    clips = db.list_clips(project_id)
    if req.clip_ids is not None:
        id_set = set(req.clip_ids)
        clips = [c for c in clips if c.id in id_set]

    rendered = [c for c in clips if c.status == "rendered" and c.output_path and Path(c.output_path).is_file()]
    if not rendered:
        raise HTTPException(status_code=400, detail="No rendered clips available to export")

    dest_dir = Path(req.export_dir) / sanitize_filename(project.name)
    dest_dir.mkdir(parents=True, exist_ok=True)
    exported: list[str] = []

    for clip in rendered:
        assert clip.output_path is not None
        base_name = f"rank-{clip.rank:02d}-{sanitize_filename(clip.title)}"
        mp4_dest = dest_dir / f"{base_name}.mp4"
        shutil.copy2(clip.output_path, mp4_dest)
        exported.append(str(mp4_dest))

        if req.include_linkedin_txt:
            txt_dest = dest_dir / f"{base_name}-linkedin.txt"
            txt_content = (
                f"TITLE: {clip.title}\n"
                f"SCORE: {clip.score}/100\n\n"
                f"HOOK:\n{clip.hook}\n\n"
                f"POST & CTA:\n{clip.cta}\n\n"
                f"WHY IT WORKS:\n{clip.reason}\n"
            )
            txt_dest.write_text(txt_content, encoding="utf-8")
            exported.append(str(txt_dest))

        if req.include_srt and transcript is not None:
            srt_dest = dest_dir / f"{base_name}.srt"
            write_srt_file(srt_dest, transcript, clip.start_ms, clip.end_ms)
            exported.append(str(srt_dest))

    return ExportResponse(export_dir=str(dest_dir), exported_files=exported)


@router.get("/jobs/{job_id}")
def get_job(job_id: str) -> dict[str, object]:
    job = orchestrator.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    return job.to_event("job_status")
