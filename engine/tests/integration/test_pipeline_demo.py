import subprocess
from pathlib import Path

from winnow_engine.config import settings
from winnow_engine.ffmpeg.ffprobe import probe_media
from winnow_engine.models.clip import Clip
from winnow_engine.models.transcript import Transcript, TranscriptSegment, WordTimestamp
from winnow_engine.pipeline.stages.render import run_render_clip


def test_render_pipeline_end_to_end(tmp_path: Path, monkeypatch):
    monkeypatch.setattr(settings, "data_dir", tmp_path)
    monkeypatch.setattr(settings, "models_dir", tmp_path / "models")

    src_video = tmp_path / "sample.mp4"
    subprocess.run(
        [
            settings.ffmpeg,
            "-y",
            "-f",
            "lavfi",
            "-i",
            "testsrc=duration=4:size=1280x720:rate=30",
            "-f",
            "lavfi",
            "-i",
            "sine=frequency=440:duration=4",
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-c:a",
            "aac",
            str(src_video),
        ],
        check=True,
        capture_output=True,
    )

    media = probe_media(src_video)
    assert media.width == 1280
    assert media.height == 720
    assert media.has_audio is True

    transcript = Transcript(
        project_id="demo1",
        duration_ms=4000,
        segments=[
            TranscriptSegment(
                id=0,
                start_ms=500,
                end_ms=3000,
                text="Authority comes from specificity.",
                words=[
                    WordTimestamp(word="Authority", start_ms=500, end_ms=1100),
                    WordTimestamp(word="comes", start_ms=1150, end_ms=1500),
                    WordTimestamp(word="from", start_ms=1550, end_ms=1800),
                    WordTimestamp(word="specificity.", start_ms=1850, end_ms=2900),
                ],
            )
        ],
    )
    clip = Clip(
        id="clip1",
        project_id="demo1",
        rank=1,
        title="Authority From Specificity",
        hook="Why specificity beats volume",
        reason="Concrete B2B takeaway",
        cta="Follow for more",
        score=92,
        start_ms=200,
        end_ms=3500,
        crop_mode="center",
        caption_style="founder",
    )

    out_path, crop_x = run_render_clip(
        clip,
        source_path=src_video,
        media=media,
        transcript=transcript,
    )
    assert out_path.is_file()
    assert crop_x == 0.5

    rendered_info = probe_media(out_path)
    assert rendered_info.width == 1080
    assert rendered_info.height == 1920
    assert rendered_info.has_audio is True
