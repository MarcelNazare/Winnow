# ADR 0004: Local Video Playback via HTTP Range Streaming

## Context
Tauri WebViews across Windows, macOS, and Linux have inconsistent support for `file://` URLs and custom asset protocols when seeking inside large MP4 files.

## Decision
Serve local source episodes and rendered 9:16 clips over HTTP with `Accept-Ranges: bytes` (`206 Partial Content`) from `GET /api/media/stream?path=...` in `routes_probe.py`.

## Consequences
- Native HTML5 `<video>` seeking works identically in both `pnpm dev` browser mode and the Tauri desktop WebView.
- Zero extra Tauri video plugins required.
