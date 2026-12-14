from winnow_engine.utils.timecode import (
    format_duration,
    ms_to_ass_time,
    ms_to_ffmpeg_time,
    ms_to_srt_time,
)


def test_ms_to_ass_time():
    assert ms_to_ass_time(0) == "0:00:00.00"
    assert ms_to_ass_time(1250) == "0:00:01.25"
    assert ms_to_ass_time(65430) == "0:01:05.43"
    assert ms_to_ass_time(3661000) == "1:01:01.00"


def test_ms_to_srt_time():
    assert ms_to_srt_time(0) == "00:00:00,000"
    assert ms_to_srt_time(1255) == "00:00:01,255"
    assert ms_to_srt_time(3661005) == "01:01:01,005"


def test_ms_to_ffmpeg_time():
    assert ms_to_ffmpeg_time(90500) == "00:01:30.500"


def test_format_duration():
    assert format_duration(0) == "00:00"
    assert format_duration(45000) == "00:45"
    assert format_duration(125000) == "02:05"
    assert format_duration(3665000) == "1:01:05"
