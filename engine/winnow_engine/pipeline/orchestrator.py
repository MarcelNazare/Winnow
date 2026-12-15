from __future__ import annotations

import logging
import threading
import uuid
from concurrent.futures import ThreadPoolExecutor

from winnow_engine.config import settings
from winnow_engine.db import get_db
from winnow_engine.pipeline.job import JobState
from winnow_engine.pipeline.stages.extract_audio import run_extract_audio
from winnow_engine.pipeline.stages.probe import run_probe
from winnow_engine.pipeline.stages.render import run_render_clip
from winnow_engine.pipeline.stages.select_clips import run_select_clips
from winnow_engine.pipeline.stages.track_faces import run_track_faces
from winnow_engine.pipeline.stages.transcribe import run_transcribe

log = logging.getLogger("winnow_engine.orchestrator")


class PipelineOrchestrator:
    def __init__(self) -> None:
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="winnow-job")
        self._jobs: dict[str, JobState] = {}
        self._lock = threading.Lock()

    def get_job(self, job_id: str) -> JobState | None:
        with self._lock:
            return self._jobs.get(job_id)

    def list_project_jobs(self, project_id: str) -> list[JobState]:
        with self._lock:
            return [j for j in self._jobs.values() if j.project_id == project_id]

    def _emit(self, job: JobState, event_type: str) -> None:
        from winnow_engine.api.ws_jobs import broadcaster
        broadcaster.emit_threadsafe(job.to_event(event_type))

    def start_process_project(
        self,
        project_id: str,
        *,
        force_transcribe: bool = False,
        force_select: bool = False,
        target_clips: int | None = None,
    ) -> JobState:
        job = JobState(
            id=uuid.uuid4().hex[:12],
            project_id=project_id,
            kind="process_project",
            status="queued",
            stage="queued",
            message="Queued episode processing",
        )
        with self._lock:
            self._jobs[job.id] = job
        self._emit(job, "job_started")
        self._executor.submit(
            self._run_process_project,
            job,
            force_transcribe,
            force_select,
            target_clips,
        )
        return job

    def _run_process_project(
        self,
        job: JobState,
        force_transcribe: bool,
        force_select: bool,
        target_clips: int | None,
    ) -> None:
        db = get_db()
        try:
            job.status = "running"
            project = db.get_project(job.project_id)
            if not project:
                raise ValueError(f"Project {job.project_id} not found")

            user_settings = settings.load_user_settings()

            # 1. Probe if missing
            media = project.media
            if media is None:
                job.stage = "probing"
                job.progress = 0.05
                job.message = "Inspecting video metadata"
                self._emit(job, "job_progress")
                media = run_probe(project.source_path)
                db.update_project(project.id, status="probed", media=media, clear_error=True)

            # 2. Transcribe if missing or forced
            transcript = None if force_transcribe else db.get_transcript(project.id)
            if transcript is None:
                if not media.has_audio:
                    raise ValueError("Source video has no audio track to transcribe.")

                job.stage = "extracting_audio"
                job.progress = 0.08
                job.message = "Extracting audio track"
                self._emit(job, "job_progress")
                db.update_project(project.id, status="transcribing", clear_error=True)

                wav_path = run_extract_audio(
                    project.source_path,
                    project.id,
                    duration_ms=media.duration_ms,
                    on_progress=lambda p: self._update_progress(
                        job, "extracting_audio", 0.08 + p * 0.12, "Extracting audio track"
                    ),
                )

                job.stage = "transcribing"
                job.progress = 0.20
                job.message = f"Transcribing locally ({user_settings.whisper_model})"
                self._emit(job, "job_progress")

                transcript = run_transcribe(
                    wav_path,
                    project_id=project.id,
                    duration_ms=media.duration_ms,
                    user_settings=user_settings,
                    on_progress=lambda p, msg: self._update_progress(
                        job, "transcribing", 0.20 + p * 0.50, msg
                    ),
                )
                db.save_transcript(transcript)
                db.update_project(project.id, status="transcribed", clear_error=True)

            # 3. Select authority moments if missing or forced
            existing_clips = db.list_clips(project.id)
            if force_select or not existing_clips:
                job.stage = "selecting_clips"
                job.progress = 0.75
                job.message = "Finding authority moments with AI"
                self._emit(job, "job_progress")
                db.update_project(project.id, status="selecting", clear_error=True)

                clips = run_select_clips(
                    transcript,
                    project_id=project.id,
                    user_settings=user_settings,
                    target_clips=target_clips,
                )

                # 4. Face-aware framing pass for each selected clip
                job.stage = "framing"
                job.progress = 0.85
                job.message = "Detecting speaker framing"
                self._emit(job, "job_progress")
                for idx, clip in enumerate(clips):
                    clip.crop_x = run_track_faces(project.source_path, clip.start_ms, clip.end_ms)
                    frac = (idx + 1) / max(1, len(clips))
                    self._update_progress(
                        job,
                        "framing",
                        0.85 + frac * 0.14,
                        f"Framed clip {idx + 1}/{len(clips)}",
                    )

                db.replace_clips(project.id, clips)

            db.update_project(project.id, status="ready", clear_error=True)
            job.status = "completed"
            job.stage = "ready"
            job.progress = 1.0
            job.message = "Episode ready — clips ranked by inbound potential"
            self._emit(job, "job_completed")
        except Exception as exc:
            log.exception("process_project failed for %s", job.project_id)
            db.update_project(job.project_id, status="error", error=str(exc))
            job.status = "failed"
            job.error = str(exc)
            job.message = str(exc)
            self._emit(job, "job_failed")

    def start_render_clip(self, clip_id: str) -> JobState:
        db = get_db()
        clip = db.get_clip(clip_id)
        if not clip:
            raise ValueError(f"Clip {clip_id} not found")
        job = JobState(
            id=uuid.uuid4().hex[:12],
            project_id=clip.project_id,
            kind="render_clip",
            status="queued",
            stage="queued",
            message=f"Queued render for {clip.title}",
            clip_id=clip_id,
        )
        with self._lock:
            self._jobs[job.id] = job
        self._emit(job, "job_started")
        self._executor.submit(self._run_render_single, job, clip_id)
        return job

    def start_render_all(self, project_id: str) -> JobState:
        job = JobState(
            id=uuid.uuid4().hex[:12],
            project_id=project_id,
            kind="render_all",
            status="queued",
            stage="queued",
            message="Queued batch render",
        )
        with self._lock:
            self._jobs[job.id] = job
        self._emit(job, "job_started")
        self._executor.submit(self._run_render_all, job)
        return job

    def _run_render_single(self, job: JobState, clip_id: str) -> None:
        db = get_db()
        try:
            job.status = "running"
            clip = db.get_clip(clip_id)
            if not clip:
                raise ValueError(f"Clip {clip_id} not found")
            project = db.get_project(clip.project_id)
            if not project or not project.media:
                raise ValueError("Project media metadata missing")
            transcript = db.get_transcript(project.id)
            user_settings = settings.load_user_settings()

            db.update_clip(clip.id, status="rendering", error=None)
            job.stage = "rendering"
            job.message = f"Rendering {clip.title}"
            self._emit(job, "job_progress")

            output_path, crop_x = run_render_clip(
                clip,
                source_path=project.source_path,
                media=project.media,
                transcript=transcript,
                brand_kit=user_settings.brand_kit,
                on_progress=lambda p: self._update_progress(
                    job, "rendering", p, f"Rendering {clip.title} ({int(p * 100)}%)"
                ),
            )
            db.update_clip(
                clip.id,
                status="rendered",
                output_path=str(output_path),
                crop_x=crop_x,
                error=None,
            )
            job.status = "completed"
            job.progress = 1.0
            job.message = f"Rendered {clip.title}"
            self._emit(job, "job_completed")
        except Exception as exc:
            log.exception("render_clip failed for %s", clip_id)
            db.update_clip(clip_id, status="failed", error=str(exc))
            job.status = "failed"
            job.error = str(exc)
            job.message = str(exc)
            self._emit(job, "job_failed")

    def _run_render_all(self, job: JobState) -> None:
        db = get_db()
        try:
            job.status = "running"
            project = db.get_project(job.project_id)
            if not project or not project.media:
                raise ValueError("Project media metadata missing")
            transcript = db.get_transcript(project.id)
            user_settings = settings.load_user_settings()
            clips = [c for c in db.list_clips(project.id) if c.status != "rendered"]
            if not clips:
                job.status = "completed"
                job.progress = 1.0
                job.message = "All clips are already rendered"
                self._emit(job, "job_completed")
                return

            total = len(clips)
            for idx, clip in enumerate(clips):
                job.clip_id = clip.id
                db.update_clip(clip.id, status="rendering", error=None)
                base = idx / total
                span = 1.0 / total
                output_path, crop_x = run_render_clip(
                    clip,
                    source_path=project.source_path,
                    media=project.media,
                    transcript=transcript,
                    brand_kit=user_settings.brand_kit,
                    on_progress=lambda p, b=base, s=span, t=clip.title, i=idx: self._update_progress(
                        job,
                        "rendering",
                        b + p * s,
                        f"Rendering {i + 1}/{total}: {t} ({int(p * 100)}%)",
                    ),
                )
                db.update_clip(
                    clip.id,
                    status="rendered",
                    output_path=str(output_path),
                    crop_x=crop_x,
                    error=None,
                )

            job.clip_id = None
            job.status = "completed"
            job.progress = 1.0
            job.message = f"Rendered {total} clip(s)"
            self._emit(job, "job_completed")
        except Exception as exc:
            log.exception("render_all failed for %s", job.project_id)
            if job.clip_id:
                db.update_clip(job.clip_id, status="failed", error=str(exc))
            job.status = "failed"
            job.error = str(exc)
            job.message = str(exc)
            self._emit(job, "job_failed")

    def _update_progress(self, job: JobState, stage: str, progress: float, message: str) -> None:
        job.stage = stage
        job.progress = max(0.0, min(1.0, progress))
        job.message = message
        self._emit(job, "job_progress")


orchestrator = PipelineOrchestrator()
