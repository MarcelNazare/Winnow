from __future__ import annotations

from pydantic import BaseModel, Field


class WordTimestamp(BaseModel):
    word: str
    start_ms: int
    end_ms: int
    probability: float = 1.0


class TranscriptSegment(BaseModel):
    id: int
    start_ms: int
    end_ms: int
    text: str
    words: list[WordTimestamp] = Field(default_factory=list)


class Transcript(BaseModel):
    project_id: str
    language: str = "en"
    duration_ms: int = 0
    segments: list[TranscriptSegment] = Field(default_factory=list)

    @property
    def full_text(self) -> str:
        return " ".join(seg.text.strip() for seg in self.segments if seg.text.strip())

    def all_words(self) -> list[WordTimestamp]:
        words: list[WordTimestamp] = []
        for seg in self.segments:
            words.extend(seg.words)
        return words

    def to_timestamped_text(self) -> str:
        lines: list[str] = []
        for seg in self.segments:
            start_s = seg.start_ms / 1000.0
            end_s = seg.end_ms / 1000.0
            lines.append(f"[{start_s:.2f}s - {end_s:.2f}s] {seg.text.strip()}")
        return "\n".join(lines)
