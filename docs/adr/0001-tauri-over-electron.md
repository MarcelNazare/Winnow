# ADR 0001: Tauri v2 Over Electron

## Context
Winnow is a local-first desktop app for podcasters handling multi-gigabyte video files alongside local ML inference (`faster-whisper`) and FFmpeg encoding.

## Decision
Use **Tauri v2** (Rust + OS native WebView) instead of Electron.

## Consequences
- Small installer footprint and low idle RAM so CPU/RAM stay available for Whisper and FFmpeg.
- Native file/folder dialogs (`tauri-plugin-dialog`) and sidecar process supervision (`sidecar.rs`) without bundling Chromium.
