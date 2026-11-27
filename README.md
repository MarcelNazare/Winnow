# Winnow

Turn one podcast episode into ten branded short videos — on your laptop, uploaded nowhere.

## Status
Phase 1: foundation. Tauri shell + Python sidecar + React UI, health check wired end-to-end.

## Prereqs
- Node 20+, pnpm 9+
- Rust 1.77+ (rustup)
- Python 3.11+
- FFmpeg on PATH (dev only; bundled in prod)

## Run (dev)
```bash
# terminal 1 — Python engine
cd engine
uv -m venv .venv
.venv\Scripts\activate          # Windows
uv pip install -e .[dev]
uv run -m winnow_engine

# terminal 2 — Tauri + Vite
pnpm install
$env:WINNOW_DEV=1; pnpm tauri dev