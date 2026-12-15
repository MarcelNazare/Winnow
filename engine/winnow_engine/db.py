from __future__ import annotations

import json
import sqlite3
import threading
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from winnow_engine.config import settings
from winnow_engine.models.clip import Clip
from winnow_engine.models.schemas import MediaInfo, Project, ProjectDetail
from winnow_engine.models.transcript import Transcript, TranscriptSegment

SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS projects (
    id TEXT PRIMARY KEY,
    name TEXT NOT NULL,
    source_path TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'created',
    media_json TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS transcripts (
    project_id TEXT PRIMARY KEY REFERENCES projects(id) ON DELETE CASCADE,
    language TEXT NOT NULL DEFAULT 'en',
    duration_ms INTEGER NOT NULL DEFAULT 0,
    segments_json TEXT NOT NULL,
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS clips (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
    rank INTEGER NOT NULL,
    title TEXT NOT NULL,
    hook TEXT NOT NULL,
    reason TEXT NOT NULL,
    cta TEXT NOT NULL,
    score INTEGER NOT NULL,
    start_ms INTEGER NOT NULL,
    end_ms INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pending',
    crop_mode TEXT NOT NULL DEFAULT 'auto',
    crop_x REAL,
    caption_style TEXT NOT NULL DEFAULT 'founder',
    output_path TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_clips_project_rank ON clips(project_id, rank);

CREATE TABLE IF NOT EXISTS jobs (
    id TEXT PRIMARY KEY,
    project_id TEXT NOT NULL,
    kind TEXT NOT NULL,
    status TEXT NOT NULL,
    stage TEXT,
    progress REAL NOT NULL DEFAULT 0.0,
    message TEXT,
    error TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
"""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Database:
    def __init__(self, db_path: Path | None = None) -> None:
        self.db_path = db_path or settings.db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()
        self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30.0, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    def _init_schema(self) -> None:
        with self._lock:
            conn = self._connect()
            try:
                conn.executescript(SCHEMA_SQL)
                conn.commit()
            finally:
                conn.close()

    # --- Projects ---

    def create_project(self, project: Project) -> Project:
        now = utc_now()
        project.created_at = project.created_at or now
        project.updated_at = now
        media_json = project.media.model_dump_json() if project.media else None
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO projects (id, name, source_path, status, media_json, error, created_at, updated_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        project.id,
                        project.name,
                        project.source_path,
                        project.status,
                        media_json,
                        project.error,
                        project.created_at,
                        project.updated_at,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        return project

    def _row_to_project(self, row: sqlite3.Row, clip_count: int = 0, rendered_count: int = 0) -> Project:
        media = MediaInfo.model_validate_json(row["media_json"]) if row["media_json"] else None
        return Project(
            id=row["id"],
            name=row["name"],
            source_path=row["source_path"],
            status=row["status"],
            media=media,
            error=row["error"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
            clip_count=clip_count,
            rendered_count=rendered_count,
        )

    def list_projects(self) -> list[Project]:
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    """
                    SELECT p.*,
                           COUNT(c.id) AS clip_count,
                           SUM(CASE WHEN c.status = 'rendered' THEN 1 ELSE 0 END) AS rendered_count
                    FROM projects p
                    LEFT JOIN clips c ON c.project_id = p.id
                    GROUP BY p.id
                    ORDER BY p.created_at DESC
                    """
                ).fetchall()
                return [
                    self._row_to_project(
                        r,
                        clip_count=int(r["clip_count"] or 0),
                        rendered_count=int(r["rendered_count"] or 0),
                    )
                    for r in rows
                ]
            finally:
                conn.close()

    def get_project(self, project_id: str) -> Project | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    """
                    SELECT p.*,
                           COUNT(c.id) AS clip_count,
                           SUM(CASE WHEN c.status = 'rendered' THEN 1 ELSE 0 END) AS rendered_count
                    FROM projects p
                    LEFT JOIN clips c ON c.project_id = p.id
                    WHERE p.id = ?
                    GROUP BY p.id
                    """,
                    (project_id,),
                ).fetchone()
                if not row:
                    return None
                return self._row_to_project(
                    row,
                    clip_count=int(row["clip_count"] or 0),
                    rendered_count=int(row["rendered_count"] or 0),
                )
            finally:
                conn.close()

    def get_project_detail(self, project_id: str) -> ProjectDetail | None:
        project = self.get_project(project_id)
        if not project:
            return None
        transcript = self.get_transcript(project_id)
        clips = self.list_clips(project_id)
        return ProjectDetail(
            **project.model_dump(),
            transcript=transcript,
            clips=clips,
        )

    def update_project(
        self,
        project_id: str,
        *,
        name: str | None = None,
        status: str | None = None,
        media: MediaInfo | None = None,
        error: str | None = None,
        clear_error: bool = False,
    ) -> Project | None:
        fields: list[str] = ["updated_at = ?"]
        params: list[Any] = [utc_now()]
        if name is not None:
            fields.append("name = ?")
            params.append(name)
        if status is not None:
            fields.append("status = ?")
            params.append(status)
        if media is not None:
            fields.append("media_json = ?")
            params.append(media.model_dump_json())
        if clear_error:
            fields.append("error = NULL")
        elif error is not None:
            fields.append("error = ?")
            params.append(error)
        params.append(project_id)
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(f"UPDATE projects SET {', '.join(fields)} WHERE id = ?", params)
                conn.commit()
            finally:
                conn.close()
        return self.get_project(project_id)

    def delete_project(self, project_id: str) -> bool:
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute("DELETE FROM projects WHERE id = ?", (project_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()

    # --- Transcripts ---

    def save_transcript(self, transcript: Transcript) -> Transcript:
        now = utc_now()
        segments_json = json.dumps([s.model_dump() for s in transcript.segments])
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(
                    """
                    INSERT INTO transcripts (project_id, language, duration_ms, segments_json, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    ON CONFLICT(project_id) DO UPDATE SET
                        language = excluded.language,
                        duration_ms = excluded.duration_ms,
                        segments_json = excluded.segments_json,
                        created_at = excluded.created_at
                    """,
                    (
                        transcript.project_id,
                        transcript.language,
                        transcript.duration_ms,
                        segments_json,
                        now,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
        return transcript

    def get_transcript(self, project_id: str) -> Transcript | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute(
                    "SELECT * FROM transcripts WHERE project_id = ?",
                    (project_id,),
                ).fetchone()
                if not row:
                    return None
                raw_segments = json.loads(row["segments_json"])
                segments = [TranscriptSegment.model_validate(s) for s in raw_segments]
                return Transcript(
                    project_id=row["project_id"],
                    language=row["language"],
                    duration_ms=int(row["duration_ms"]),
                    segments=segments,
                )
            finally:
                conn.close()

    # --- Clips ---

    def _row_to_clip(self, row: sqlite3.Row) -> Clip:
        return Clip(
            id=row["id"],
            project_id=row["project_id"],
            rank=int(row["rank"]),
            title=row["title"],
            hook=row["hook"],
            reason=row["reason"],
            cta=row["cta"],
            score=int(row["score"]),
            start_ms=int(row["start_ms"]),
            end_ms=int(row["end_ms"]),
            status=row["status"],
            crop_mode=row["crop_mode"],
            crop_x=row["crop_x"],
            caption_style=row["caption_style"],
            output_path=row["output_path"],
            error=row["error"],
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def replace_clips(self, project_id: str, clips: list[Clip]) -> list[Clip]:
        now = utc_now()
        with self._lock:
            conn = self._connect()
            try:
                conn.execute("DELETE FROM clips WHERE project_id = ?", (project_id,))
                for clip in clips:
                    clip.created_at = clip.created_at or now
                    clip.updated_at = now
                    conn.execute(
                        """
                        INSERT INTO clips (
                            id, project_id, rank, title, hook, reason, cta, score,
                            start_ms, end_ms, status, crop_mode, crop_x, caption_style,
                            output_path, error, created_at, updated_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                        (
                            clip.id,
                            clip.project_id,
                            clip.rank,
                            clip.title,
                            clip.hook,
                            clip.reason,
                            clip.cta,
                            clip.score,
                            clip.start_ms,
                            clip.end_ms,
                            clip.status,
                            clip.crop_mode,
                            clip.crop_x,
                            clip.caption_style,
                            clip.output_path,
                            clip.error,
                            clip.created_at,
                            clip.updated_at,
                        ),
                    )
                conn.commit()
            finally:
                conn.close()
        return self.list_clips(project_id)

    def list_clips(self, project_id: str) -> list[Clip]:
        with self._lock:
            conn = self._connect()
            try:
                rows = conn.execute(
                    "SELECT * FROM clips WHERE project_id = ? ORDER BY rank ASC, score DESC",
                    (project_id,),
                ).fetchall()
                return [self._row_to_clip(r) for r in rows]
            finally:
                conn.close()

    def get_clip(self, clip_id: str) -> Clip | None:
        with self._lock:
            conn = self._connect()
            try:
                row = conn.execute("SELECT * FROM clips WHERE id = ?", (clip_id,)).fetchone()
                return self._row_to_clip(row) if row else None
            finally:
                conn.close()

    def update_clip(self, clip_id: str, **updates: Any) -> Clip | None:
        if not updates:
            return self.get_clip(clip_id)
        allowed = {
            "rank",
            "title",
            "hook",
            "reason",
            "cta",
            "score",
            "start_ms",
            "end_ms",
            "status",
            "crop_mode",
            "crop_x",
            "caption_style",
            "output_path",
            "error",
        }
        fields = ["updated_at = ?"]
        params: list[Any] = [utc_now()]
        for k, v in updates.items():
            if k in allowed:
                fields.append(f"{k} = ?")
                params.append(v)
        params.append(clip_id)
        with self._lock:
            conn = self._connect()
            try:
                conn.execute(f"UPDATE clips SET {', '.join(fields)} WHERE id = ?", params)
                conn.commit()
            finally:
                conn.close()
        return self.get_clip(clip_id)

    def delete_clip(self, clip_id: str) -> bool:
        with self._lock:
            conn = self._connect()
            try:
                cur = conn.execute("DELETE FROM clips WHERE id = ?", (clip_id,))
                conn.commit()
                return cur.rowcount > 0
            finally:
                conn.close()


_db_instance: Database | None = None


def get_db() -> Database:
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
