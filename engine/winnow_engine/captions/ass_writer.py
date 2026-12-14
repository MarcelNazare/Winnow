from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from winnow_engine.captions.styles import CaptionStyleSpec, resolve_caption_style
from winnow_engine.config import BrandKitConfig
from winnow_engine.models.transcript import Transcript, WordTimestamp
from winnow_engine.utils.timecode import ms_to_ass_time


@dataclass
class WordCue:
    text: str
    start_ms: int
    end_ms: int


def extract_clip_words(
    transcript: Transcript,
    clip_start_ms: int,
    clip_end_ms: int,
) -> list[WordCue]:
    """Return word cues relative to clip_start_ms for words inside [clip_start_ms, clip_end_ms]."""
    cues: list[WordCue] = []
    for seg in transcript.segments:
        if seg.end_ms <= clip_start_ms or seg.start_ms >= clip_end_ms:
            continue
        if seg.words:
            for w in seg.words:
                if w.end_ms <= clip_start_ms or w.start_ms >= clip_end_ms:
                    continue
                rel_start = max(0, w.start_ms - clip_start_ms)
                rel_end = max(rel_start + 50, min(clip_end_ms - clip_start_ms, w.end_ms - clip_start_ms))
                text = w.word.strip()
                if text:
                    cues.append(WordCue(text=text, start_ms=rel_start, end_ms=rel_end))
        else:
            # Fallback if segment has no word-level timestamps: distribute evenly
            tokens = [t for t in seg.text.strip().split() if t]
            if not tokens:
                continue
            seg_s = max(0, seg.start_ms - clip_start_ms)
            seg_e = min(clip_end_ms - clip_start_ms, seg.end_ms - clip_start_ms)
            span = max(100, seg_e - seg_s)
            step = span / len(tokens)
            for idx, tok in enumerate(tokens):
                ws = int(round(seg_s + idx * step))
                we = int(round(seg_s + (idx + 1) * step))
                cues.append(WordCue(text=tok, start_ms=ws, end_ms=max(ws + 40, we)))
    return cues


def group_words_into_lines(
    cues: list[WordCue],
    *,
    max_words: int = 4,
    max_chars: int = 24,
    pause_gap_ms: int = 450,
) -> list[list[WordCue]]:
    groups: list[list[WordCue]] = []
    current: list[WordCue] = []
    current_chars = 0

    for cue in cues:
        gap = cue.start_ms - current[-1].end_ms if current else 0
        would_exceed_words = len(current) >= max_words
        would_exceed_chars = current and (current_chars + 1 + len(cue.text) > max_chars)
        ends_sentence = bool(current and current[-1].text.rstrip().endswith((".", "?", "!")))

        if current and (would_exceed_words or would_exceed_chars or gap > pause_gap_ms or ends_sentence):
            groups.append(current)
            current = []
            current_chars = 0

        current.append(cue)
        current_chars += len(cue.text) + (1 if len(current) > 1 else 0)

    if current:
        groups.append(current)
    return groups


def _escape_ass_text(text: str) -> str:
    return text.replace("\\", "\\\\").replace("{", "\\{").replace("}", "\\}")


def build_ass_content(
    transcript: Transcript,
    clip_start_ms: int,
    clip_end_ms: int,
    *,
    style_name: str = "founder",
    brand_kit: BrandKitConfig | None = None,
) -> str:
    spec: CaptionStyleSpec = resolve_caption_style(style_name, brand_kit)
    cues = extract_clip_words(transcript, clip_start_ms, clip_end_ms)
    groups = group_words_into_lines(cues)

    header = "\n".join([
        "[Script Info]",
        "Title: Winnow Captions",
        "ScriptType: v4.00+",
        "PlayResX: 1080",
        "PlayResY: 1920",
        "WrapStyle: 2",
        "ScaledBorderAndShadow: yes",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, "
        "Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, "
        "Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Default,{spec.font_name},{spec.font_size},{spec.primary_ass},{spec.accent_ass},"
        f"{spec.outline_ass},{spec.back_ass},{spec.bold},0,0,0,100,100,0,0,1,{spec.outline},"
        f"{spec.shadow},{spec.alignment},60,60,{spec.margin_v},1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
    ])

    events: list[str] = []
    for group in groups:
        for active_idx, active_word in enumerate(group):
            w_start = active_word.start_ms
            # Extend to next word's start inside the same group so there is no flicker
            if active_idx + 1 < len(group):
                w_end = max(active_word.end_ms, group[active_idx + 1].start_ms)
            else:
                w_end = active_word.end_ms
            if w_end <= w_start:
                w_end = w_start + 60

            parts: list[str] = []
            for j, w in enumerate(group):
                word_txt = w.text.upper() if spec.uppercase else w.text
                escaped = _escape_ass_text(word_txt)
                if j == active_idx:
                    parts.append(f"{{\\c{spec.accent_ass}}}{escaped}{{\\c{spec.primary_ass}}}")
                else:
                    parts.append(escaped)

            line_text = " ".join(parts)
            events.append(
                f"Dialogue: 0,{ms_to_ass_time(w_start)},{ms_to_ass_time(w_end)},Default,,0,0,0,,{line_text}"
            )

    return header + "\n" + "\n".join(events) + "\n"


def write_ass_file(
    output_path: str | Path,
    transcript: Transcript,
    clip_start_ms: int,
    clip_end_ms: int,
    *,
    style_name: str = "founder",
    brand_kit: BrandKitConfig | None = None,
) -> Path:
    p = Path(output_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    content = build_ass_content(
        transcript,
        clip_start_ms,
        clip_end_ms,
        style_name=style_name,
        brand_kit=brand_kit,
    )
    p.write_text(content, encoding="utf-8")
    return p
