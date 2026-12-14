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

[![Status](https://img.shields.io/badge/status-shipping-d4f47a?style=flat-square)](#roadmap)
[![Built with](https://img.shields.io/badge/built%20with-Tauri%20·%20Rust%20·%20Python%20·%20React-f5f5f6?style=flat-square)](#stack)
[![License](https://img.shields.io/badge/license-proprietary-5a5a63?style=flat-square)](#license)

[**Download**](#download--install) · [**Build from source**](#build-from-source) · [**Architecture**](#architecture) · [**Docs**](#docs)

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

## Download & install

Pre-built installers are attached to every GitHub Release.

### Windows (x64)

Download either installer from the [latest release](../../releases/latest):

- **`Winnow_<version>_x64_en-US.msi`** — standard MSI installer
- **`Winnow_<version>_x64-setup.exe`** — NSIS installer, same app

> ⚠️ **SmartScreen warning is expected.** The Windows builds are currently unsigned. When you run the installer, Windows will show "Windows protected your PC." Click **More info** → **Run anyway**. Code signing is on the roadmap.

### Linux (x64)

- **`winnow_<version>_amd64.AppImage`** — portable, no install required. `chmod +x` and run.
- **`winnow_<version>_amd64.deb`** — Debian/Ubuntu package. `sudo dpkg -i winnow_<version>_amd64.deb`

Requires WebKitGTK 4.1 (`libwebkit2gtk-4.1-dev` on Ubuntu 22.04+).

### macOS

Not available yet. Apple Silicon and Intel builds are on the roadmap — see [Roadmap](#roadmap).

### First run

1. Winnow needs a **Gemini API key** for clip selection. Get a free one at [aistudio.google.com](https://aistudio.google.com) → *Get API key* → *Create API key*.
2. Launch Winnow and paste the key into **Settings → API Keys**.
3. Drop in a video. On the first transcription, Winnow downloads the Whisper model (~150 MB). After that, transcription and rendering are fully offline.

FFmpeg is bundled with the installer — no separate install needed.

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
- **LLM Selection:** Google Gemini (`google-genai`, free tier `gemini-3.5-flash-lite` by default) or any OpenAI-compatible / local endpoint (Ollama, `llama.cpp`)
- **Framing & Video:** OpenCV face detection + FFmpeg (`libx264`, `yuv420p`, `aac`, `subtitles`/libass)
- **Database:** SQLite (`~/.winnow/winnow.db`)

---

## Build from source

For contributors and self-builders.

### Prerequisites

- **Node 20+** and **pnpm 9+**
- **Rust 1.94+** via [rustup](https://rustup.rs) — required by `tauri-plugin-dialog 2.9.0`. Run `rustup update stable` if you're on an older toolchain.
- **Python 3.11+** and **[uv](https://docs.astral.sh/uv/)**
- **FFmpeg & FFprobe on PATH** for dev mode (or set `FFMPEG_PATH` in `.env`). Production builds bundle FFmpeg automatically.

### 1. Configure environment (optional)

```bash
cp .env.example .env
```

Add your Gemini API key here, or configure it later inside the app under **Settings & Brand Kit**.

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

### 3. Terminal 2 — React UI or Tauri desktop app

Browser dev mode:

```bash
pnpm install
pnpm dev
```

Full Tauri desktop window:

```powershell
# Windows (PowerShell)
$env:WINNOW_DEV="1"; pnpm tauri dev
```

```bash
# macOS / Linux
WINNOW_DEV=1 pnpm tauri dev
```

`WINNOW_DEV=1` tells the Rust shell **not** to spawn its own sidecar — it connects to the engine you started manually. In production builds, the Rust shell spawns the bundled `winnow-engine` binary automatically, so you don't need to start anything by hand.

---

## Production

Two paths: use the pre-built installers above, or build them yourself.

### Run a production build locally

```bash
pnpm install
pnpm tauri build
```

This compiles the Rust shell in release mode and produces native installers for the current platform:

| Platform | Output location |
|---|---|
| Windows | `src-tauri/target/release/bundle/msi/` and `.../nsis/` |
| Linux | `src-tauri/target/release/bundle/appimage/` and `.../deb/` |
| macOS | `src-tauri/target/release/bundle/dmg/` (not yet enabled in CI) |

**Important:** the build requires `src-tauri/resources/python-engine/` and `src-tauri/resources/ffmpeg/` to contain the sidecar binary and FFmpeg binary before `tauri build` runs. Those directories are populated by the release workflow. For local builds, run the sidecar packaging script first:

```bash
# Build the Python sidecar into a single executable
cd engine
uv sync
uv run pyinstaller --onefile --name winnow-engine --distpath dist winnow_engine/__main__.py

# Copy it into Tauri resources
cd ..
mkdir -p src-tauri/resources/python-engine
cp engine/dist/winnow-engine* src-tauri/resources/python-engine/
```

The FFmpeg binary is fetched per-platform via `imageio-ffmpeg` — see `.github/workflows/release.yml` for the exact steps. On Windows you can shortcut with:

```powershell
uv pip install imageio-ffmpeg
python -c "import imageio_ffmpeg, shutil, pathlib; shutil.copy2(imageio_ffmpeg.get_ffmpeg_exe(), (pathlib.Path('src-tauri/resources/ffmpeg') / 'ffmpeg.exe').parent.mkdir(parents=True, exist_ok=True) or 'src-tauri/resources/ffmpeg/ffmpeg.exe')"
```

Then `pnpm tauri build` produces installers that ship with both binaries embedded.

### Automated releases (GitHub Actions)

Every version tag triggers a full release build.

**Cut a release:**

```powershell
# 1. Bump the version in three files (must match):
#    - src-tauri/tauri.conf.json → "version"
#    - src-tauri/Cargo.toml       → version = "x.y.z"
#    - package.json               → "version"
git add src-tauri/tauri.conf.json src-tauri/Cargo.toml package.json
git commit -m "chore: bump version to 1.0.0"

# 2. Tag and push
git tag v1.0.0
git push origin main --tags
```

The workflow ([`.github/workflows/release.yml`](.github/workflows/release.yml)) then:

1. **Preflight** — verifies the tag matches `tauri.conf.json`'s version. If they don't match, the build aborts before doing any work.
2. **Build matrix** — runs on Windows and Linux in parallel.
3. For each platform: builds the Python sidecar with PyInstaller, fetches the correct FFmpeg binary, compiles the Tauri app, and packages the installer.
4. **Publish** — creates a **draft** GitHub release with all installers attached. Review the draft, then publish.

**Manual trigger** (no tag):

Go to **Actions → Release → Run workflow** and choose `draft: true` (default) or `false`. Useful for testing the pipeline or re-running a failed release without re-tagging.

**Secrets.** The only secret the workflow needs is `GITHUB_TOKEN`, which is provided automatically by GitHub Actions. Optional secrets for macOS signing and auto-update signing are documented in the workflow file — you don't need them to ship.

### Continuous integration

Every push and PR runs [`.github/workflows/ci.yml`](.github/workflows/ci.yml):

- Python: `ruff` lint, format check, import check, `pytest`
- Frontend: `tsc --noEmit`, `pnpm build`
- Rust: `cargo fmt --check`, `cargo clippy -- -D warnings`, `cargo check`

CI does **not** produce installers — that's the release workflow's job. This keeps PR feedback under ~5 minutes.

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
| **5** | Distribution — PyInstaller sidecar bundling, installers, CI, release workflow | **Shipping** |
| **6** | Polish — macOS builds, code signing (Win + macOS), auto-updater, brand-kit export presets | Planned |

### Coming in v1.x

- **macOS builds** (Apple Silicon and Intel)
- **Windows code signing** — eliminates the SmartScreen warning
- **macOS notarization** — eliminates the Gatekeeper warning
- **Auto-updater** via Tauri's built-in updater
- **Brand kits** — custom caption fonts, colours, logo placement
- **Batch processing** — multiple videos at once
- **Export presets** for LinkedIn, TikTok, YouTube Shorts, and Instagram Reels

---

## Project layout

```
winnow/
├── .github/
│   └── workflows/      ci.yml, release.yml
│
├── src-tauri/          Rust shell — spawns + supervises the engine, native dialogs
│   ├── src/            main.rs, lib.rs, sidecar.rs, commands/, db/schema.sql
│   ├── capabilities/   Tauri v2 permissions
│   ├── resources/      Bundled at build time: python-engine/, ffmpeg/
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
├── licenses/           Third-party license texts (FFmpeg LGPL, Tauri MIT/Apache, faster-whisper MIT)
├── scripts/            Dev + build helpers
├── docs/               Architecture, API reference, ADRs, prompts, packaging
│
├── EULA.md             End User License Agreement
├── LICENSE             All rights reserved (proprietary)
└── README.md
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

**Proprietary. All rights reserved.**

Winnow is not open-source. Use is governed by the **End User License Agreement** in [`EULA.md`](EULA.md), which is bundled with every installer and available at `https://<your-site>/legal/eula`. By installing or using Winnow you agree to its terms.

The `LICENSE` file at the repo root grants no rights to the source code — it exists to make the proprietary status explicit.

### Third-party components

Winnow bundles or depends on the following open-source components. Their license texts are included in the [`licenses/`](licenses/) directory and shipped alongside every installer:

- **FFmpeg** — LGPL-2.1+. Source available at [ffmpeg.org](https://ffmpeg.org).
- **Tauri** — MIT and Apache-2.0.
- **faster-whisper** — MIT.
- **OpenCV** — Apache-2.0.
- **Google GenAI SDK** — Apache-2.0.

When you distribute a Winnow installer, keep the `licenses/` folder intact — that's the LGPL attribution requirement for the bundled FFmpeg.

---

## Support

- **Email:** realmarcelnazare@gmail.com
- **Issues:** [github.com/your-username/winnow/issues](https://github.com/your-username/winnow/issues)
- **Refunds:** within 30 days of purchase, per the [EULA](EULA.md).

