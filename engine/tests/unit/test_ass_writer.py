from winnow_engine.captions.ass_writer import build_ass_content
from winnow_engine.captions.styles import hex_to_ass_color
from winnow_engine.config import BrandKitConfig
from winnow_engine.models.transcript import Transcript, TranscriptSegment, WordTimestamp


def test_hex_to_ass_color():
    assert hex_to_ass_color("#d4f47a") == "&H007AF4D4"
    assert hex_to_ass_color("#f5f5f6") == "&H00F6F5F5"


def test_build_ass_content_contains_word_highlights():
    transcript = Transcript(
        project_id="p1",
        duration_ms=10000,
        segments=[
            TranscriptSegment(
                id=0,
                start_ms=2000,
                end_ms=4000,
                text="Clarity beats volume.",
                words=[
                    WordTimestamp(word="Clarity", start_ms=2000, end_ms=2500),
                    WordTimestamp(word="beats", start_ms=2550, end_ms=3000),
                    WordTimestamp(word="volume.", start_ms=3050, end_ms=3700),
                ],
            )
        ],
    )
    ass = build_ass_content(
        transcript,
        clip_start_ms=2000,
        clip_end_ms=4000,
        style_name="founder",
        brand_kit=BrandKitConfig(accent_color="#d4f47a"),
    )
    assert "[Script Info]" in ass
    assert "PlayResX: 1080" in ass
    assert "PlayResY: 1920" in ass
    assert "Dialogue: 0,0:00:00.00," in ass
    assert "{\\c&H007AF4D4}Clarity{\\c&H00F6F5F5}" in ass
