from __future__ import annotations

from pathlib import Path

from winnow_engine.captions.ass_writer import extract_clip_words, group_words_into_lines
from winnow_engine.models.transcript import Transcript
from winnow_engine.utils.timecode import ms_to_srt_time


def build_srt_content(
    transcript: Transcript,
    clip_start_ms: int,
    clip_end_ms: int,
) -> str:
    cues = extract_clip_words(transcript, clip_start_ms, clip_end_ms)
    groups = group_words_into_lines(cues, max_words=6, max_chars=38)
    blocks: list[str] = []
    for idx, group in enumerate(groups, start=1):
        start = ms_to_srt_time(group[0].start_ms)
        end = ms_to_srt_time(group[-1].end_ms)
        text = " ".join(w.text for w in group)
        blocks.append(f"{idx}\n{start} --> {end}\n{text}")
    return "\n\n".join(blocks) + ("\n" if blocks else "")


def write_srt_file(
    output_path: str | Path,
    transcript: Transcript,
    clip_start_ms: int,
    clip_end_ms: int,
) -> Path:
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(build_srt_content(transcript, clip_start_ms, clip_end_ms), encoding="utf-8")
    return p
