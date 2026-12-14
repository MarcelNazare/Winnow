from winnow_engine.ffmpeg.commands import build_render_clip_cmd, compute_vertical_crop_rect


def test_compute_vertical_crop_rect_16_9():
    w, h, x, y = compute_vertical_crop_rect(1920, 1080, crop_center_x=0.5)
    assert h == 1080
    assert w == 608
    assert y == 0
    assert x == (1920 - 608) // 2


def test_compute_vertical_crop_rect_clamps_edges():
    w, h, x, y = compute_vertical_crop_rect(1920, 1080, crop_center_x=0.0)
    assert x == 0
    w2, h2, x2, y2 = compute_vertical_crop_rect(1920, 1080, crop_center_x=1.0)
    assert x2 == 1920 - w2


def test_build_render_clip_cmd_includes_subtitles_and_scale():
    cmd = build_render_clip_cmd(
        "C:/videos/ep.mp4",
        "C:/out/clip.mp4",
        start_ms=5000,
        end_ms=35000,
        src_width=1920,
        src_height=1080,
        crop_center_x=0.5,
        ass_path="C:/captions/c1.ass",
        ffmpeg_bin="ffmpeg",
    )
    joined = " ".join(cmd)
    assert "scale=1080:1920:flags=lanczos" in joined
    assert "subtitles='C\\:/captions/c1.ass'" in joined
    assert "libx264" in joined
