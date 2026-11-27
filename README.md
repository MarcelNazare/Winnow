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

[![Status](https://img.shields.io/badge/status-phase%201%20complete-d4f47a?style=flat-square)](#roadmap)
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
- **Offline-capable** — works on planes, in studios, on bad WiFi.
- **Buy once, own it** — no per-minute credits, no seat pricing, no "we changed our plans" emails.
- **Fast** — no upload wait, no queue, no rate limits.

---

## What it does

| | |
|---|---|
| **Reads the full episode** | Local Whisper transcription with word-level timestamps. |
| **Finds authority moments** | AI scores every segment for hook strength, completeness, and whether it makes the speaker sound worth talking to. |
| **Ranks by inbound potential** | You get a shortlist of ten, not a haystack of a hundred. |
| **Snaps cuts to clean boundaries** | Every clip starts and ends on a sentence, not mid-word. |
| **Reframes to 9:16** | Face-aware crop path keeps the speaker centered — no manual crop tool. |
| **Burns branded captions** | Animated, on-brand, word-by-word. |
| **Suggests hook + CTA** | You don't have to write the LinkedIn post either. |
| **Exports to a folder** | Drag into LinkedIn, Shorts, or TikTok. Done. |

---

## Architecture

Winnow is three processes, cleanly separated:

```
┌─────────────────────────────────────────────────────────────┐
│  src-tauri/    Rust shell                                   │
│  Owns the OS, the window, process lifecycle. Never does AI. │
└──────────────────────────────┬──────────────────────────────┘
                               │ spawns + supervises
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  engine/       Python sidecar (FastAPI)                     │
│  Transcription, clip selection, FFmpeg orchestration.       │
│  Runs on 127.0.0.1:8756. Independently testable.            │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP + WebSocket
                               ▼
┌─────────────────────────────────────────────────────────────┐
│  src/          React UI (Vite + TypeScript)                 │
│  Polls sidecar health, renders state, drives the pipeline.  │
└─────────────────────────────────────────────────────────────┘
```

**The property that makes this buildable:** the Python engine runs standalone. You can develop and test the entire AI pipeline with `python -m winnow_engine` and `curl`, without ever launching Tauri. The Rust shell and React UI are just the wrapper.

---

## Stack

- **Shell:** Tauri 2, Rust 2021
- **UI:** React 18, Vite 5, TypeScript 5, Tailwind 3, Zustand
- **Engine:** Python 3.11+, FastAPI, Uvicorn, Pydantic
- **Transcription:** `faster-whisper` (GPU/CPU) — ships in Phase 2
- **LLM:** BYO API key (OpenAI/Anthropic) with offline `llama.cpp` mode — Phase 3
- **Video:** bundled LGPL FFmpeg — Phase 4
- **Database:** SQLite (project files) — Phase 2

---

## Prerequisites

- **Node 20+** and **pnpm 9+**
- **Rust 1.77+** via [rustup](https://rustup.rs)
- **Python 3.11+**
- **FFmpeg on PATH** (dev only — production bundles its own)

Windows users: install **PowerShell 7** (`winget install Microsoft.PowerShell`). Windows PowerShell 5.1 writes UTF-8 with BOM, which will corrupt config files and break Rust/Cargo/Python parsing in confusing ways.

---

## Getting started

Two terminals, that's it.

### Terminal 1 — Python engine

```bash
cd engine
python -m venv .venv
.venv\Scripts\activate           # Windows
# source .venv/bin/activate      # macOS / Linux

pip install -e .[dev]
python -m winnow_engine
```

Wait for:
```
[winnow-engine] ready on http://127.0.0.1:8756
```

Sanity check: `curl http://127.0.0.1:8756/api/health` returns JSON with version, uptime, Python, and platform.

### Terminal 2 — Tauri + Vite

```bash
# from the project root
pnpm install
pnpm tauri icon assets/icons/icon.png   # one-time, needs a 1024×1024 PNG

# Windows
set WINNOW_DEV=1 && pnpm tauri dev
# macOS / Linux
WINNOW_DEV=1 pnpm tauri dev
```

First run compiles Rust (~2–5 min). A 1280×820 window opens. Bottom-right pill should read **Engine online** in green.

`WINNOW_DEV=1` tells the Rust shell **not** to spawn its own sidecar — it connects to the one you started manually. In production that flag is absent and Rust spawns the bundled binary instead.

---

## Building

```bash
pnpm tauri build
```

> Packaging is stubbed in Phase 1. Full PyInstaller + FFmpeg bundling, macOS notarization, and Windows code signing land in Phase 4. Until then, `tauri build` produces a dev-flavored artifact without the bundled engine.

---

## Roadmap

| Phase | Focus | Status |
|---|---|---|
| **1** | Tauri shell + Python sidecar + React UI, live health check | ✅ Complete |
| **2** | Media pipeline — probe, transcribe (local Whisper), render, drop-video-get-clip UI | Next |
| **3** | AI selection — structure detection, LLM clip ranking, hook and CTA generation | Planned |
| **4** | Polish — captions, face-aware crop, brand kits, packaging, signing | Planned |
| **5** | Distribution — CI, installers, auto-updater, first paid release | Planned |

---

## Project layout

```
winnow/
├── src-tauri/          Rust shell — spawns + supervises the engine
│   ├── src/            main.rs, lib.rs, sidecar.rs, commands/
│   ├── resources/      Bundled FFmpeg + PyInstaller engine (Phase 4)
│   └── tauri.conf.json
│
├── src/                React UI
│   ├── components/     layout/, onboarding/, episode/, clips/, settings/, ui/
│   ├── hooks/          useSidecar, useJob, useProject (Phase 2+)
│   ├── lib/            api.ts (engine client), tauri.ts (command wrappers)
│   └── stores/         Zustand
│
├── engine/             Python sidecar — independently runnable
│   └── winnow_engine/
│       ├── api/        HTTP routes
│       ├── pipeline/   Orchestrator + stages (Phase 2+)
│       ├── providers/  Pluggable transcribe / llm / face / render
│       └── ffmpeg/     Command builders + runner
│
├── public/             Static assets (hero image, icons)
├── assets/             Source brand assets
├── scripts/            Dev + build helpers
└── docs/               Architecture, ADRs, prompts
```

---

## Docs

- [`docs/architecture.md`](docs/architecture.md) — how the three layers fit together
- [`docs/adr/`](docs/adr/) — architecture decision records
- [`docs/prompts/clip-selection.md`](docs/prompts/clip-selection.md) — the clip-ranking prompt (treated as product, not code)

---

## The moat

When you look at the tree and ask "what's defensible here?" — it's not the scaffolding. It's these five:

- `engine/winnow_engine/prompts/clip_selection_v1.txt` — the ranking prompt
- `engine/winnow_engine/pipeline/stages/snap_bounds.py` — boundary snapping
- `engine/winnow_engine/pipeline/stages/track_faces.py` — crop path smoothing
- `src-tauri/src/sidecar.rs` — packaging robustness across OSes
- `src/components/clips/ClipCard.tsx` — how a ranked clip *feels* to review

Everything else is plumbing that gets touched once. Treat those five like product.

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

## ⚠️ If you want the alt text literally as you wrote it

The snippet you gave had `alt="Winnow — AI-powered video clipping platform"`. That's the exact phrase the positioning work moved away from — "AI-powered" is generic, "clipping platform" is the category the app is trying to escape. Alt text is read by screen readers and search-indexed, so it's worth making it match how you actually want to be described.

If you'd rather keep your original wording, swap the `<img>` line for:

```html
<img
  src="public/images/winnow-hero.png"
  alt="Winnow — AI-powered video clipping platform"
  width="100%"
/>
```

But the version in the file above — *"turn one podcast episode into a month of authority content, on your laptop"* — will rank better, reads better aloud, and reinforces the pitch every time someone inspects the page.

---
