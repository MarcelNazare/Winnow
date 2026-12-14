from __future__ import annotations

from fastapi import APIRouter, HTTPException

from winnow_engine.db import get_db
from winnow_engine.models.schemas import JobResponse, ProcessProjectRequest
from winnow_engine.models.transcript import Transcript
from winnow_engine.pipeline.orchestrator import orchestrator

router = APIRouter(tags=["transcribe"])


@router.post("/projects/{project_id}/process", response_model=JobResponse)
def process_project(project_id: str, req: ProcessProjectRequest | None = None) -> JobResponse:
    project = get_db().get_project(project_id)
    if not project:
        raise HTTPException(status_code=404, detail="Project not found")
    body = req or ProcessProjectRequest()
    job = orchestrator.start_process_project(
        project_id,
        force_transcribe=body.force_transcribe,
        force_select=body.force_select,
        target_clips=body.target_clips,
    )
    return JobResponse(job_id=job.id, project_id=project_id, kind=job.kind, status=job.status)


@router.get("/projects/{project_id}/transcript", response_model=Transcript)
def get_transcript(project_id: str) -> Transcript:
    transcript = get_db().get_transcript(project_id)
    if not transcript:
        raise HTTPException(status_code=404, detail="Transcript not found")
    return transcript
