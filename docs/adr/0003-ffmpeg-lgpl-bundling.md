# ADR 0003: FFmpeg LGPL Bundling

## Context
Winnow uses FFmpeg/FFprobe for audio extraction, 9:16 reframing, `.ass` subtitle burning (`libass`), and H.264 MP4 rendering, while Winnow itself is proprietary software.

## Decision
Bundle or invoke standalone FFmpeg/FFprobe binaries built under LGPL-compatible flags (resolved via `WINNOW_FFMPEG_PATH` / `FFMPEG_PATH` or `PATH` in `ffmpeg/locator.py`) rather than linking GPL libraries statically into the Rust binary.

## Consequences
- Preserves proprietary licensing of Winnow while complying with FFmpeg LGPL requirements.
- Allows users to swap in a custom FFmpeg build via `.env` (`FFMPEG_PATH`).
