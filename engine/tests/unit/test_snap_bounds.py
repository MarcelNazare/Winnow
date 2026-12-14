from winnow_engine.models.transcript import Transcript, TranscriptSegment, WordTimestamp
from winnow_engine.pipeline.stages.snap_bounds import snap_clip_bounds


def _sample_transcript() -> Transcript:
    words = [
        WordTimestamp(word="Most", start_ms=1000, end_ms=1300),
        WordTimestamp(word="founders", start_ms=1320, end_ms=1800),
        WordTimestamp(word="sell", start_ms=1850, end_ms=2100),
        WordTimestamp(word="features.", start_ms=2150, end_ms=2600),
        WordTimestamp(word="Buyers", start_ms=3000, end_ms=3400),
        WordTimestamp(word="buy", start_ms=3450, end_ms=3700),
        WordTimestamp(word="clarity.", start_ms=3750, end_ms=4300),
        WordTimestamp(word="Here", start_ms=4800, end_ms=5100),
        WordTimestamp(word="is", start_ms=5150, end_ms=5300),
        WordTimestamp(word="why.", start_ms=5350, end_ms=5800),
    ]
    return Transcript(
        project_id="p1",
        language="en",
        duration_ms=7000,
        segments=[TranscriptSegment(id=0, start_ms=1000, end_ms=5800, text="...", words=words)],
    )


def test_snap_bounds_prefers_sentence_boundaries():
    t = _sample_transcript()
    # Raw start is mid-sentence ("buy" at 3450), raw end is mid-sentence ("is" at 5300)
    start_ms, end_ms = snap_clip_bounds(t, 3300, 5200, tolerance_ms=2500)
    # Should snap start to "Buyers" (3000 - 80 = 2920) and end to "why." (5800 + 150 = 5950)
    assert start_ms == 2920
    assert end_ms == 5950
