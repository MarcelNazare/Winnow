from __future__ import annotations

from dataclasses import dataclass, field
from typing import Literal

JobStatus = Literal["queued", "running", "completed", "failed"]


@dataclass
class JobState:
    id: str
    project_id: str
    kind: str
    status: JobStatus = "queued"
    stage: str = ""
    progress: float = 0.0
    message: str = ""
    error: str | None = None
    clip_id: str | None = None
    extra: dict[str, object] = field(default_factory=dict)

    def to_event(self, event_type: str) -> dict[str, object]:
        return {
            "type": event_type,
            "job_id": self.id,
            "project_id": self.project_id,
            "kind": self.kind,
            "status": self.status,
            "stage": self.stage,
            "progress": round(self.progress, 4),
            "message": self.message,
            "error": self.error,
            "clip_id": self.clip_id,
        }
