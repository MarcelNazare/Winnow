from __future__ import annotations

from fastapi import APIRouter, HTTPException

from winnow_engine.db import get_db
from winnow_engine.models.clip import Clip
from winnow_engine.models.schemas import JobResponse, UpdateClipRequest
from winnow_engine.pipeline.orchestrator import orchestrator

router = APIRouter(tags=["select"])


@router.post("/projects/{project_id}/select", response_model=JobResponse)
def reselect_clips(project_id: str) -> JobResponse:
    db = get_db()
    project = db.get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    if not db.get_transcript(project_id):
        raise HTTPException(status_code=400, detail="Project has not been transcribed yet")
    job = orchestrator.start_process_project(project_id, force_select=True)
    return JobResponse(job_id=job.id, project_id=project_id, kind=job.kind, status=job.status)


@router.patch("/clips/{clip_id}", response_model=Clip)
def update_clip(clip_id: str, req: UpdateClipRequest) -> Clip:
    db = get_db()
    existing = db.get_clip(clip_id)
    if not existing:
        raise HTTPException(status_code=404, detail="Clip not found")

    updates = req.model_dump(exclude_none=True)
    if "start_ms" in updates and "end_ms" in updates and updates["end_ms"] <= updates["start_ms"]:
        raise HTTPException(status_code=400, detail="end_ms must be greater than start_ms")

    render_affecting = {"start_ms", "end_ms", "crop_mode", "crop_x", "caption_style"}
    if any(k in updates for k in render_affecting):
        updates["status"] = "pending"
        updates["output_path"] = None
        updates["error"] = None

    updated = db.update_clip(clip_id, **updates)
    if not updated:
        raise HTTPException(status_code=404, detail="Clip not found")
    return updated


@router.delete("/clips/{clip_id}")
def delete_clip(clip_id: str) -> dict[str, bool]:
    deleted = get_db().delete_clip(clip_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Clip not found")
    return {"deleted": True}
