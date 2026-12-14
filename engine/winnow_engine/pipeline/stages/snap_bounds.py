from __future__ import annotations

from winnow_engine.models.transcript import Transcript, WordTimestamp


def snap_clip_bounds(
    transcript: Transcript,
    raw_start_ms: int,
    raw_end_ms: int,
    *,
    duration_ms: int | None = None,
    tolerance_ms: int = 2500,
) -> tuple[int, int]:
    """Snap [raw_start_ms, raw_end_ms] to clean sentence/word boundaries so clips never cut mid-word."""
    words: list[WordTimestamp] = transcript.all_words()
    max_ms = duration_ms if duration_ms and duration_ms > 0 else transcript.duration_ms
    if max_ms <= 0 and words:
        max_ms = words[-1].end_ms

    if not words:
        s = max(0, raw_start_ms)
        e = max(s + 1000, min(max_ms or raw_end_ms, raw_end_ms))
        return s, e

    # Identify sentence-start word indices (index 0 or preceded by sentence-ending punctuation)
    sentence_starts: list[int] = [0]
    sentence_ends: list[int] = []
    for i, w in enumerate(words):
        txt = w.word.strip()
        if txt.endswith((".", "?", "!")):
            sentence_ends.append(i)
            if i + 1 < len(words):
                sentence_starts.append(i + 1)
    if not sentence_ends or sentence_ends[-1] != len(words) - 1:
        sentence_ends.append(len(words) - 1)

    # Snap start: prefer sentence start within tolerance, else nearest word start
    best_start_idx = min(
        range(len(words)),
        key=lambda i: abs(words[i].start_ms - raw_start_ms),
    )
    sent_start_candidates = [
        i for i in sentence_starts if abs(words[i].start_ms - raw_start_ms) <= tolerance_ms
    ]
    if sent_start_candidates:
        best_start_idx = min(
            sent_start_candidates,
            key=lambda i: abs(words[i].start_ms - raw_start_ms),
        )
    snapped_start = max(0, words[best_start_idx].start_ms - 80)

    # Snap end: prefer sentence end within tolerance, else nearest word end after snapped_start
    valid_end_indices = [i for i in range(len(words)) if words[i].end_ms > snapped_start + 1500]
    if not valid_end_indices:
        valid_end_indices = [len(words) - 1]

    best_end_idx = min(
        valid_end_indices,
        key=lambda i: abs(words[i].end_ms - raw_end_ms),
    )
    sent_end_candidates = [
        i
        for i in sentence_ends
        if i in valid_end_indices and abs(words[i].end_ms - raw_end_ms) <= tolerance_ms
    ]
    if sent_end_candidates:
        best_end_idx = min(
            sent_end_candidates,
            key=lambda i: abs(words[i].end_ms - raw_end_ms),
        )

    snapped_end = words[best_end_idx].end_ms + 150
    if max_ms and max_ms > 0:
        snapped_end = min(max_ms, snapped_end)
    if snapped_end <= snapped_start:
        snapped_end = min(max_ms or (snapped_start + 5000), snapped_start + 5000)

    return snapped_start, snapped_end
