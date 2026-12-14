# Winnow

<div align="center">
  <img
    src="public/images/winnow-hero.png"
    alt="Winnow — turn one podcast episode into a month of authority content, on your laptop"
    width="100%"
  />
</div>

<br />

<div align="center">

**Turn one podcast episode into ten branded short videos — on your laptop, uploaded nowhere.**

[![Status](https://img.shields.io/badge/status-v0.1%20studio%20ready-d4f47a?style=flat-square)](#roadmap)
[![Built with](https://img.shields.io/badge/built%20with-Tauri%20·%20Rust%20·%20Python%20·%20React-f5f5f6?style=flat-square)](#architecture)
[![License](https://img.shields.io/badge/license-proprietary-5a5a63?style=flat-square)](#license)

</div>

---

## What it is

Winnow is a **desktop app for founder-led B2B podcasts**. Drop in a long-form episode and it finds the ten strongest expert moments — the contrarian take, the client story, the framework — then exports them as branded, captioned vertical videos ranked by inbound potential.

It runs entirely on your machine. **Your unreleased episodes and client stories never leave your laptop.** No upload, no cloud render, no third party holding your interviews. You buy it once instead of subscribing forever.

> Your podcast is a sales asset. Winnow makes it findable.

---

## Why desktop

Every other podcast clipping tool is cloud SaaS. You upload a two-hour interview to someone else's servers, wait, and hope the AI picks good moments. Then you pay monthly, forever, for the privilege.

Winnow inverts that:

- **Private by architecture** — not "we promise not to look." The file never leaves the disk.
- **Offline-capable** — transcription, reframing, captioning, and rendering all run locally.
- **Buy once, own it** — no per-minute credits, no seat pricing, no "we changed our plans" emails.
- **Fast** — no upload wait, no queue, no rate limits.

---

## What it does

| | |
|---|---|
| **Reads the full episode** | Local `faster-whisper` transcription with word-level timestamps and VAD filtering. |
| **Finds authority moments** | AI scores every segment for hook strength, completeness, and whether it makes the speaker sound worth talking to. |
| **Ranks by inbound potential** | You get a shortlist of up to ten ranked clips, not a haystack of a hundred. |
| **Snaps cuts to clean boundaries** | Every clip snaps to sentence/word boundaries, never cutting mid-word. |
| **Reframes to 9:16** | OpenCV face-aware crop path keeps the speaker centered (with center/left/right overrides). |
| **Burns branded captions** | Word-highlighted `.ass` captions (`Founder`, `Minimal`, `Bold`) burned in via FFmpeg. |
| **Suggests hook + CTA** | Ready-to-post LinkedIn opening hook, post body, and CTA per clip. |
| **Exports to a folder** | Batch-export rendered MP4s + LinkedIn `.txt` + optional `.srt` into a clean folder. |

---

## Architecture

Winnow is three processes, cleanly separated:

```
┌─────────────────────────────────────────────────────────────┐
│  src-tauri/    Rust shell                                   │
│  Owns the OS, native file dialogs, process lifecycle.       │
└──────────────────────────────┬──────────────────────────────┘
                               │ spawns + supervises
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  engine/       Python sidecar (FastAPI)                     │
│  Transcription, clip selection, face framing, FFmpeg.       │
│  Runs on 127.0.0.1:8756. Independently testable.            │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP + WebSocket
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  src/          React UI (Vite + TypeScript)                 │
│  Polls sidecar health, streams jobs, renders the studio.    │
└─────────────────────────────────────────────────────────────┘
```

See [`docs/architecture.md`](docs/architecture.md) and [`docs/api.md`](docs/api.md) for full details.

---

## Stack

- **Shell:** Tauri 2, Rust 2021 (`tauri-plugin-shell`, `tauri-plugin-dialog`)
- **UI:** React 18, Vite 5, TypeScript 5, Tailwind CSS 3
- **Engine:** Python 3.11+, FastAPI, Uvicorn, Pydantic v2
- **Transcription:** `faster-whisper` (CPU/CUDA, word-level timestamps)
- **LLM Selection:** Google Gemini (`google-genai`, free tier `gemini-2.5-flash` by default) or any OpenAI-compatible / local endpoint (Ollama, `llama.cpp`)
- **Framing & Video:** OpenCV face detection + FFmpeg (`libx264`, `yuv420p`, `aac`, `subtitles`/libass)
- **Database:** SQLite (`~/.winnow/winnow.db`)

---

## Prerequisites

- **Node 20+** and **pnpm 9+**
- **Rust 1.77+** via [rustup](https://rustup.rs) (required for Tauri desktop build)
- **Python 3.11+** and **[uv](https://docs.astral.sh/uv/)**
- **FFmpeg & FFprobe on PATH** (or set `FFMPEG_PATH` in `.env`)

---

## Getting started

Two terminals, that's it.

### 1. Configure environment (optional)

Copy `.env.example` to `.env` and add your Gemini API key (or configure it inside the app under **Settings & Brand Kit**):

```bash
cp .env.example .env
```

### 2. Terminal 1 — Python engine

```bash
cd engine
uv sync --extra dev
uv run python -m winnow_engine
```

Wait for:
```
[winnow-engine] ready on http://127.0.0.1:8756
```

Sanity check: `curl http://127.0.0.1:8756/api/health` returns JSON with version, uptime, Python, and FFmpeg path.

### 3. Terminal 2 — React UI or Tauri Desktop App

For browser dev mode:
```bash
pnpm install
pnpm dev
```

For the full Tauri desktop window:
```powershell
# Windows (PowerShell)
$env:WINNOW_DEV="1"; pnpm tauri dev
```
```bash
# macOS / Linux
WINNOW_DEV=1 pnpm tauri dev
```

`WINNOW_DEV=1` tells the Rust shell **not** to spawn its own sidecar — it connects to the engine you started manually. In production builds, Rust spawns the bundled `winnow-engine` binary automatically.

---

## Testing

```bash
# Python engine unit + integration tests (including live FFmpeg 9:16 render test)
cd engine
uv run pytest -v

# Frontend type-check & production bundle
pnpm build
```

---

## Roadmap

| Phase | Focus | Status |
|---|---|---|
| **1** | Tauri shell + Python sidecar + React UI + live health check | Complete |
| **2** | Media pipeline — probe, local `faster-whisper` transcription, SQLite library, dropzone UI | Complete |
| **3** | AI selection — B2B authority prompt, Gemini structured output, sentence-boundary snapping, hooks & CTAs | Complete |
| **4** | Studio & Polish — OpenCV face-aware 9:16 reframe, word-highlighted `.ass` captions, Brand Kit, folder export | Complete |
| **5** | Distribution — PyInstaller sidecar bundling, code signing, auto-updater, installers | In Progress |

---

## Project layout

```
winnow/
├── src-tauri/          Rust shell — spawns + supervises the engine, native dialogs
│   ├── src/            main.rs, lib.rs, sidecar.rs, commands/, db/schema.sql
│   ├── capabilities/   Tauri v2 permissions
│   └── tauri.conf.json
│
├── src/                React Studio UI
│   ├── components/     layout/, episode/, project/, clips/, settings/, ui/
│   ├── hooks/          useSidecar.ts
│   ├── lib/            api.ts, ws.ts, tauri.ts, format.ts
│   └── types/          api.ts, clip.ts, project.ts
│
├── engine/             Python sidecar — independently runnable & testable
│   ├── winnow_engine/
│   │   ├── api/        REST routes + /api/ws/jobs WebSocket
│   │   ├── captions/   ASS word-highlight & SRT writers + Brand Kit styles
│   │   ├── ffmpeg/     Locator, ffprobe, command builders, progress runner
│   │   ├── models/     Pydantic domain & API schemas
│   │   ├── pipeline/   Orchestrator, job state, and processing stages
│   │   ├── prompts/    clip_selection_v1.txt + loader
│   │   └── providers/  faster-whisper, Gemini, OpenAI-compatible, OpenCV face
│   └── tests/          Unit + integration test suite
│
├── public/             Static assets (hero/header images)
├── assets/             Source brand assets & icons
├── scripts/            Dev + build helpers
└── docs/               Architecture, API reference, ADRs, prompts, packaging
```

---

## Docs

- [`docs/architecture.md`](docs/architecture.md) — how the three layers, database, and pipeline fit together
- [`docs/api.md`](docs/api.md) — HTTP & WebSocket API contract
- [`docs/prompts/clip-selection.md`](docs/prompts/clip-selection.md) — the B2B authority clip-ranking prompt
- [`docs/adr/`](docs/adr/) — architecture decision records
- [`docs/packaging/`](docs/packaging/) — PyInstaller bundling, code signing, and notarization guides

---

## License

Proprietary. All rights reserved.

Bundled FFmpeg is distributed under the LGPL (see `docs/packaging/` for license text and source offer). Winnow itself is not open-source.
```

---

## 🩹 Before you commit

**1. Create the image folder:**

```cmd
mkdir public\images 2>nul
```

**2. Save your hero image at `public\images\winnow-hero.png`** — use the Midjourney/Flux prompt from earlier, or a real screenshot of the app once Phase 2 lands. 16:9 or 16:10, at least 1920px wide.

**3. Verify the path resolves on GitHub:**

```cmd
dir public\images\winnow-hero.png
```

Must show a non-zero file size. GitHub renders `public/images/winnow-hero.png` in a README only if the file is committed at exactly that relative path — no leading slash, no `./`, no URL-encoding.

**4. Confirm `public/` isn't gitignored:**

```cmd
git check-ignore public\images\winnow-hero.png
```

Should print nothing. If it prints a path, something in `.gitignore` is catching `public/` — fix before committing.

**5. Commit:**

```cmd
git add README.md public/images/winnow-hero.png
git commit -m "docs: rewrite README with hero image, positioning, and Phase 1 state"
```

---
