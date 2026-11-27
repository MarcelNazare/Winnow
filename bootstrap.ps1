# Winnow — Phase 1 bootstrap. Writes all source files with content.
$ErrorActionPreference = 'Stop'

function Write-File($path, $content) {
    $dir = Split-Path $path -Parent
    if ($dir -and -not (Test-Path $dir)) {
        New-Item -ItemType Directory -Force -Path $dir | Out-Null
    }
    Set-Content -Path $path -Value $content -NoNewline -Encoding utf8
    Write-Host "  wrote $path"
}

# Cleanup mislocated files from scaffold
Write-Host "Cleaning up..."
Remove-Item -Path 'src\vite.config.ts','src\index.html','src\tsconfig.json','src\tailwind.config.ts' -ErrorAction SilentlyContinue
Remove-Item -Path 'pnpm-workspace.yaml' -ErrorAction SilentlyContinue

Write-Host "Writing root configs..."

Write-File 'vite.config.ts' @'
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  clearScreen: false,
  server: {
    port: 1420,
    strictPort: true,
    host: "127.0.0.1",
    watch: { ignored: ["**/src-tauri/**", "**/engine/**"] },
  },
  envPrefix: ["VITE_", "TAURI_"],
  build: { target: "es2021", sourcemap: false },
});
'@

Write-File 'tsconfig.json' @'
{
  "compilerOptions": {
    "target": "ES2021",
    "useDefineForClassFields": true,
    "lib": ["ES2021", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "baseUrl": ".",
    "paths": { "@/*": ["src/*"] }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
'@

Write-File 'tsconfig.node.json' @'
{
  "compilerOptions": {
    "composite": true,
    "skipLibCheck": true,
    "module": "ESNext",
    "moduleResolution": "bundler",
    "allowSyntheticDefaultImports": true,
    "strict": true
  },
  "include": ["vite.config.ts"]
}
'@

Write-File 'postcss.config.js' @'
export default { plugins: { tailwindcss: {}, autoprefixer: {} } };
'@

Write-File 'tailwind.config.ts' @'
import type { Config } from "tailwindcss";
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: { DEFAULT: "#0a0a0b", surface: "#131316", raised: "#1a1a1f" },
        ink: { DEFAULT: "#f5f5f6", muted: "#a1a1a8", faint: "#5a5a63" },
        accent: { DEFAULT: "#d4f47a", hover: "#e2fca0" },
        ok: "#6cd66c", warn: "#f5b547", err: "#f55f5f",
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "sans-serif"],
        mono: ["JetBrains Mono", "monospace"],
      },
    },
  },
  plugins: [],
} satisfies Config;
'@

Write-File 'index.html' @'
<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>Winnow</title>
  </head>
  <body>
    <div id="root"></div>
    <script type="module" src="/src/main.tsx"></script>
  </body>
</html>
'@

Write-Host "Writing Rust/Tauri files..."

Write-File 'src-tauri\Cargo.toml' @'
[package]
name = "winnow"
version = "0.1.0"
description = "Winnow — podcast to branded clips, locally"
authors = ["Winnow"]
edition = "2021"
rust-version = "1.77"

[lib]
name = "winnow_lib"
crate-type = ["staticlib", "cdylib", "rlib"]

[build-dependencies]
tauri-build = { version = "2", features = [] }

[dependencies]
tauri = { version = "2", features = [] }
tauri-plugin-shell = "2"
serde = { version = "1", features = ["derive"] }
serde_json = "1"
thiserror = "2"
log = "0.4"
env_logger = "0.11"

[profile.release]
codegen-units = 1
lto = true
opt-level = "s"
panic = "abort"
strip = true
'@

Write-File 'src-tauri\build.rs' @'
fn main() { tauri_build::build() }
'@

Write-File 'src-tauri\tauri.conf.json' @'
{
  "$schema": "https://schema.tauri.app/config/2",
  "productName": "Winnow",
  "version": "0.1.0",
  "identifier": "app.winnow.desktop",
  "build": {
    "beforeDevCommand": "pnpm dev",
    "devUrl": "http://127.0.0.1:1420",
    "beforeBuildCommand": "pnpm build",
    "frontendDist": "../dist"
  },
  "app": {
    "windows": [
      {
        "title": "Winnow",
        "width": 1280,
        "height": 820,
        "minWidth": 960,
        "minHeight": 640,
        "resizable": true,
        "fullscreen": false,
        "decorations": true
      }
    ],
    "security": { "csp": null }
  },
  "bundle": {
    "active": true,
    "targets": "all",
    "icon": [
      "icons/32x32.png",
      "icons/128x128.png",
      "icons/128x128@2x.png",
      "icons/icon.icns",
      "icons/icon.ico"
    ],
    "resources": {
      "resources/ffmpeg/*": "ffmpeg/",
      "resources/python-engine/*": "python-engine/"
    }
  }
}
'@

Write-File 'src-tauri\capabilities\default.json' @'
{
  "$schema": "../gen/schemas/desktop-schema.json",
  "identifier": "default",
  "description": "Default capabilities for the Winnow main window",
  "windows": ["main"],
  "permissions": ["core:default", "shell:allow-open"]
}
'@

Write-File 'src-tauri\src\main.rs' @'
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

fn main() { winnow_lib::run(); }
'@

Write-File 'src-tauri\src\lib.rs' @'
mod commands;
mod error;
mod events;
mod paths;
mod sidecar;
mod state;

use tauri::Manager;
use state::AppState;

pub fn run() {
    env_logger::Builder::from_env(
        env_logger::Env::default().default_filter_or("winnow=info,tauri=warn"),
    ).init();

    let app = tauri::Builder::default()
        .plugin(tauri_plugin_shell::init())
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
            commands::settings::get_sidecar_status,
            commands::updates::get_app_info,
        ])
        .setup(|app| {
            let handle = app.handle().clone();
            if let Err(e) = sidecar::spawn_if_needed(&handle) {
                log::error!("sidecar spawn failed: {e}");
            }
            Ok(())
        })
        .build(tauri::generate_context!())
        .expect("error while building Winnow");

    app.run(|app_handle, event| {
        if let tauri::RunEvent::ExitRequested { .. } = event {
            sidecar::shutdown(app_handle);
        }
    });
}
'@

Write-File 'src-tauri\src\error.rs' @'
use serde::Serialize;

#[derive(Debug, thiserror::Error)]
pub enum AppError {
    #[error("io error: {0}")] Io(#[from] std::io::Error),
    #[error("tauri error: {0}")] Tauri(#[from] tauri::Error),
    #[error("sidecar error: {0}")] Sidecar(String),
    #[error("{0}")] Other(String),
}

impl Serialize for AppError {
    fn serialize<S: serde::Serializer>(&self, s: S) -> Result<S::Ok, S::Error> {
        s.serialize_str(&self.to_string())
    }
}

pub type AppResult<T> = Result<T, AppError>;
'@

Write-File 'src-tauri\src\paths.rs' @'
use std::path::PathBuf;
use tauri::{AppHandle, Manager, Runtime};
use crate::error::{AppError, AppResult};

pub fn projects_dir<R: Runtime>(app: &AppHandle<R>) -> AppResult<PathBuf> {
    let base = app.path().app_data_dir()
        .map_err(|e| AppError::Other(format!("no app data dir: {e}")))?;
    let dir = base.join("projects");
    std::fs::create_dir_all(&dir)?;
    Ok(dir)
}

pub fn resource_dir<R: Runtime>(app: &AppHandle<R>) -> AppResult<PathBuf> {
    app.path().resource_dir()
        .map_err(|e| AppError::Other(format!("no resource dir: {e}")))
}
'@

Write-File 'src-tauri\src\state.rs' @'
use std::process::Child;
use std::sync::Mutex;

#[derive(Default)]
pub struct SidecarState {
    pub child: Option<Child>,
    pub pid: Option<u32>,
}

pub struct AppState {
    pub sidecar: Mutex<SidecarState>,
}

impl Default for AppState {
    fn default() -> Self {
        Self { sidecar: Mutex::new(SidecarState::default()) }
    }
}
'@

Write-File 'src-tauri\src\sidecar.rs' @'
use std::process::Command;
use tauri::{AppHandle, Manager, Runtime};
use crate::error::{AppError, AppResult};
use crate::paths;
use crate::state::AppState;

pub fn spawn_if_needed<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let dev = std::env::var("WINNOW_DEV").ok().as_deref() == Some("1");
    if dev {
        log::info!("WINNOW_DEV=1 — skipping sidecar spawn (expect external engine on :8756)");
        return Ok(());
    }
    spawn(app)
}

fn spawn<R: Runtime>(app: &AppHandle<R>) -> AppResult<()> {
    let exe_name = if cfg!(windows) { "winnow-engine.exe" } else { "winnow-engine" };
    let resource_dir = paths::resource_dir(app)?;
    let exe_path = resource_dir.join("python-engine").join(exe_name);
    if !exe_path.exists() {
        return Err(AppError::Sidecar(format!("sidecar not found at {}", exe_path.display())));
    }
    let mut cmd = Command::new(&exe_path);
    cmd.env("WINNOW_ENGINE_HOST", "127.0.0.1");
    cmd.env("WINNOW_ENGINE_PORT", "8756");
    let ffmpeg_name = if cfg!(windows) { "ffmpeg.exe" } else { "ffmpeg" };
    let ffmpeg_path = resource_dir.join("ffmpeg").join(ffmpeg_name);
    if ffmpeg_path.exists() { cmd.env("WINNOW_FFMPEG_PATH", ffmpeg_path); }
    #[cfg(windows)]
    {
        use std::os::windows::process::CommandExt;
        const CREATE_NO_WINDOW: u32 = 0x0800_0000;
        cmd.creation_flags(CREATE_NO_WINDOW);
    }
    let child = cmd.spawn().map_err(|e| AppError::Sidecar(format!("spawn failed: {e}")))?;
    let pid = child.id();
    let state = app.state::<AppState>();
    let mut guard = state.sidecar.lock()
        .map_err(|_| AppError::Sidecar("sidecar lock poisoned".into()))?;
    guard.pid = Some(pid);
    guard.child = Some(child);
    log::info!("spawned sidecar pid={pid}");
    Ok(())
}

pub fn shutdown<R: Runtime>(app: &AppHandle<R>) {
    let state = match app.try_state::<AppState>() { Some(s) => s, None => return };
    let mut guard = match state.sidecar.lock() { Ok(g) => g, Err(_) => return };
    if let Some(mut child) = guard.child.take() {
        log::info!("killing sidecar pid={}", child.id());
        let _ = child.kill();
        let _ = child.wait();
    }
    guard.pid = None;
}

pub fn status<R: Runtime>(app: &AppHandle<R>) -> (bool, Option<u32>) {
    let state = match app.try_state::<AppState>() { Some(s) => s, None => return (false, None) };
    match state.sidecar.lock() { Ok(g) => (g.pid.is_some(), g.pid), Err(_) => (false, None) }
}
'@

Write-File 'src-tauri\src\events.rs' @'
// Reserved for Phase 2: emit sidecar/job progress to the frontend.
'@

Write-File 'src-tauri\src\commands\mod.rs' @'
pub mod settings;
pub mod updates;
'@

Write-File 'src-tauri\src\commands\settings.rs' @'
use serde::Serialize;
use tauri::{AppHandle, Runtime};
use crate::sidecar;

#[derive(Serialize)]
pub struct SidecarStatus {
    pub running: bool,
    pub pid: Option<u32>,
    pub engine_url: String,
}

#[tauri::command]
pub fn get_sidecar_status<R: Runtime>(app: AppHandle<R>) -> SidecarStatus {
    let (running, pid) = sidecar::status(&app);
    SidecarStatus { running, pid, engine_url: "http://127.0.0.1:8756".to_string() }
}
'@

Write-File 'src-tauri\src\commands\updates.rs' @'
use serde::Serialize;

#[derive(Serialize)]
pub struct AppInfo {
    pub name: String,
    pub version: String,
}

#[tauri::command]
pub fn get_app_info() -> AppInfo {
    AppInfo { name: "Winnow".to_string(), version: env!("CARGO_PKG_VERSION").to_string() }
}
'@

Write-Host "Writing React frontend..."

Write-File 'src\main.tsx' @'
import React from "react";
import ReactDOM from "react-dom/client";
import App from "./App";
import "./styles/globals.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode><App /></React.StrictMode>
);
'@

Write-File 'src\styles\tokens.css' @'
:root {
  --bg: #0a0a0b;
  --bg-surface: #131316;
  --bg-raised: #1a1a1f;
  --ink: #f5f5f6;
  --ink-muted: #a1a1a8;
  --ink-faint: #5a5a63;
  --accent: #d4f47a;
  --accent-hover: #e2fca0;
  --ok: #6cd66c;
  --warn: #f5b547;
  --err: #f55f5f;
}
'@

Write-File 'src\styles\globals.css' @'
@import "./tokens.css";

@tailwind base;
@tailwind components;
@tailwind utilities;

html, body, #root { height: 100%; margin: 0; }

body {
  background: var(--bg);
  color: var(--ink);
  font-family: Inter, system-ui, -apple-system, sans-serif;
  -webkit-font-smoothing: antialiased;
  overflow: hidden;
}

::selection { background: var(--accent); color: var(--bg); }
'@

Write-File 'src\types\api.ts' @'
export interface HealthResponse {
  status: string;
  version: string;
  uptime_seconds: number;
  python: string;
  platform: string;
  ffmpeg: string;
  data_dir: string;
}

export interface SidecarStatus {
  running: boolean;
  pid: number | null;
  engine_url: string;
}

export interface AppInfo { name: string; version: string; }
'@

Write-File 'src\lib\tauri.ts' @'
import { invoke } from "@tauri-apps/api/core";
import type { AppInfo, SidecarStatus } from "@/types/api";

export async function getSidecarStatus(): Promise<SidecarStatus> {
  return invoke<SidecarStatus>("get_sidecar_status");
}

export async function getAppInfo(): Promise<AppInfo> {
  return invoke<AppInfo>("get_app_info");
}
'@

Write-File 'src\lib\api.ts' @'
import type { HealthResponse } from "@/types/api";

const BASE = "http://127.0.0.1:8756/api";

async function get<T>(path: string, timeoutMs = 1500): Promise<T> {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), timeoutMs);
  try {
    const res = await fetch(`${BASE}${path}`, { signal: ctrl.signal });
    if (!res.ok) throw new Error(`HTTP ${res.status}`);
    return (await res.json()) as T;
  } finally { clearTimeout(t); }
}

export function health(): Promise<HealthResponse> {
  return get<HealthResponse>("/health");
}
'@

Write-File 'src\hooks\useSidecar.ts' @'
import { useEffect, useState } from "react";
import { health } from "@/lib/api";
import type { HealthResponse } from "@/types/api";

export type SidecarPhase = "connecting" | "ready" | "offline";

export interface SidecarState {
  phase: SidecarPhase;
  info: HealthResponse | null;
  error: string | null;
}

const POLL_MS = 1500;

export function useSidecar(): SidecarState {
  const [state, setState] = useState<SidecarState>({ phase: "connecting", info: null, error: null });

  useEffect(() => {
    let cancelled = false;
    async function tick() {
      try {
        const info = await health();
        if (!cancelled) setState({ phase: "ready", info, error: null });
      } catch (e) {
        if (!cancelled) setState({
          phase: "offline", info: null,
          error: e instanceof Error ? e.message : String(e),
        });
      }
    }
    tick();
    const id = setInterval(tick, POLL_MS);
    return () => { cancelled = true; clearInterval(id); };
  }, []);

  return state;
}
'@

Write-File 'src\components\ui\Button.tsx' @'
import type { ButtonHTMLAttributes, PropsWithChildren } from "react";

type Variant = "primary" | "ghost";

interface Props extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
}

const base =
  "inline-flex items-center justify-center gap-2 rounded-lg px-4 py-2 text-sm font-medium transition-colors focus:outline-none focus-visible:ring-2 focus-visible:ring-accent/40 disabled:opacity-50";

const variants: Record<Variant, string> = {
  primary: "bg-accent text-bg hover:bg-accent-hover",
  ghost: "bg-bg-raised text-ink hover:bg-bg-surface border border-white/5",
};

export function Button({ variant = "primary", className = "", children, ...rest }: PropsWithChildren<Props>) {
  return <button className={`${base} ${variants[variant]} ${className}`} {...rest}>{children}</button>;
}
'@

Write-File 'src\components\layout\TitleBar.tsx' @'
export function TitleBar() {
  return (
    <header className="flex h-12 items-center justify-between border-b border-white/5 bg-bg-surface px-5">
      <div className="flex items-center gap-2">
        <div className="h-2 w-2 rounded-full bg-accent" />
        <span className="text-sm font-medium tracking-tight">Winnow</span>
        <span className="text-xs text-ink-faint">/ studio</span>
      </div>
      <div className="text-xs text-ink-faint">Phase 1</div>
    </header>
  );
}
'@

Write-File 'src\components\layout\StatusBar.tsx' @'
import { useSidecar } from "@/hooks/useSidecar";

const phaseLabel: Record<string, string> = {
  connecting: "Connecting to engine…",
  ready: "Engine ready",
  offline: "Engine offline",
};

const phaseColor: Record<string, string> = {
  connecting: "bg-warn",
  ready: "bg-ok",
  offline: "bg-err",
};

export function StatusBar() {
  const s = useSidecar();
  return (
    <div className="flex h-8 items-center justify-between border-t border-white/5 bg-bg-surface px-4 text-xs text-ink-muted">
      <div className="flex items-center gap-2">
        <span className={`h-2 w-2 rounded-full ${phaseColor[s.phase]}`} />
        <span>{phaseLabel[s.phase]}</span>
        {s.info && <span className="text-ink-faint">· v{s.info.version} · py{s.info.python}</span>}
      </div>
      {s.phase === "offline" && s.error && <span className="text-err">{s.error}</span>}
    </div>
  );
}
'@

Write-File 'src\App.tsx' @'
import { StatusBar } from "./components/layout/StatusBar";
import { TitleBar } from "./components/layout/TitleBar";
import { useSidecar } from "./hooks/useSidecar";

export default function App() {
  const sidecar = useSidecar();
  const ready = sidecar.phase === "ready";

  return (
    <div className="flex h-screen flex-col bg-bg text-ink">
      <TitleBar />
      <main className="flex flex-1 items-center justify-center p-8">
        <div className="max-w-xl text-center">
          <h1 className="text-4xl font-semibold tracking-tight">
            One episode in.<br /><span className="text-accent">A month of authority out.</span>
          </h1>
          <p className="mt-4 text-sm text-ink-muted">
            Winnow finds the ten moments that make you sound like the expert — and
            turns them into branded short videos. On your laptop. Uploaded nowhere.
          </p>
          <div className="mt-8 inline-flex items-center gap-3 rounded-lg border border-white/5 bg-bg-surface px-4 py-3 text-xs text-ink-muted">
            <span className={`h-2 w-2 rounded-full ${ready ? "bg-ok" : sidecar.phase === "connecting" ? "bg-warn" : "bg-err"}`} />
            {ready ? (
              <span>
                Engine online · {sidecar.info?.platform} · ffmpeg:{" "}
                <span className="font-mono text-ink-faint">{sidecar.info?.ffmpeg}</span>
              </span>
            ) : sidecar.phase === "connecting" ? (
              <span>Connecting to engine…</span>
            ) : (
              <span>
                Engine offline — start it with{" "}
                <code className="rounded bg-bg-raised px-1.5 py-0.5 font-mono text-ink">python -m winnow_engine</code>
              </span>
            )}
          </div>
          <p className="mt-6 text-xs text-ink-faint">
            Drop an episode here in Phase 2 → transcription, clip selection, render.
          </p>
        </div>
      </main>
      <StatusBar />
    </div>
  );
}
'@

Write-Host "Writing Python engine..."

Write-File 'engine\pyproject.toml' @'
[project]
name = "winnow-engine"
version = "0.1.0"
description = "Winnow local AI engine"
requires-python = ">=3.11"
dependencies = [
  "fastapi>=0.115.0",
  "uvicorn[standard]>=0.32.0",
  "pydantic>=2.9.0",
  "pydantic-settings>=2.6.0",
  "python-multipart>=0.0.12",
  "httpx>=0.27.0",
]

[project.optional-dependencies]
dev = ["pytest>=8.3.0", "pytest-asyncio>=0.24.0", "ruff>=0.7.0"]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[tool.hatch.build.targets.wheel]
packages = ["winnow_engine"]

[tool.ruff]
line-length = 100
target-version = "py311"
'@

Write-File 'engine\winnow_engine\__init__.py' @'
"""Winnow local AI engine."""
__version__ = "0.1.0"
'@

Write-File 'engine\winnow_engine\__main__.py' @'
from __future__ import annotations
import os, sys
import uvicorn

def main() -> None:
    host = os.environ.get("WINNOW_ENGINE_HOST", "127.0.0.1")
    port = int(os.environ.get("WINNOW_ENGINE_PORT", "8756"))
    level = os.environ.get("WINNOW_ENGINE_LOG_LEVEL", "info")
    print(f"[winnow-engine] binding to http://{host}:{port}", file=sys.stderr)
    uvicorn.run("winnow_engine.app:app", host=host, port=port, log_level=level, access_log=False)

if __name__ == "__main__":
    main()
'@

Write-File 'engine\winnow_engine\config.py' @'
from __future__ import annotations
from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_prefix="WINNOW_", case_sensitive=False)

    engine_host: str = "127.0.0.1"
    engine_port: int = 8756
    engine_log_level: str = "info"
    ffmpeg_path: str | None = None
    data_dir: Path = Path.home() / ".winnow"
    models_dir: Path = Path.home() / ".winnow" / "models"

    @property
    def ffmpeg(self) -> str:
        return self.ffmpeg_path or "ffmpeg"

    @property
    def ffprobe(self) -> str:
        if self.ffmpeg_path:
            p = Path(self.ffmpeg_path)
            name = "ffprobe.exe" if p.suffix.lower() == ".exe" else "ffprobe"
            return str(p.with_name(name))
        return "ffprobe"

settings = Settings()
'@

Write-File 'engine\winnow_engine\logging.py' @'
from __future__ import annotations
import logging, sys

def configure(level: str = "info") -> None:
    h = logging.StreamHandler(sys.stderr)
    h.setFormatter(logging.Formatter("[winnow-engine] %(levelname)-5s %(name)s: %(message)s"))
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(h)
    root.setLevel(level.upper())
'@

Write-File 'engine\winnow_engine\app.py' @'
from __future__ import annotations
from contextlib import asynccontextmanager
from typing import AsyncIterator
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from winnow_engine import __version__
from winnow_engine.api import routes_health
from winnow_engine.config import settings
from winnow_engine.logging import configure

@asynccontextmanager
async def lifespan(_app: FastAPI) -> AsyncIterator[None]:
    configure(settings.engine_log_level)
    print(f"[winnow-engine] ready on http://{settings.engine_host}:{settings.engine_port}")
    yield
    print("[winnow-engine] shutting down")

def create_app() -> FastAPI:
    app = FastAPI(title="Winnow Engine", version=__version__, lifespan=lifespan)
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://127.0.0.1:1420", "http://localhost:1420",
            "tauri://localhost", "https://tauri.localhost",
        ],
        allow_methods=["*"],
        allow_headers=["*"],
    )
    app.include_router(routes_health.router, prefix="/api")
    return app

app = create_app()
'@

Write-File 'engine\winnow_engine\api\__init__.py' @'
"""HTTP routes for the Winnow engine."""
'@

Write-File 'engine\winnow_engine\api\routes_health.py' @'
from __future__ import annotations
import platform, sys
from time import time
from fastapi import APIRouter
from pydantic import BaseModel
from winnow_engine import __version__
from winnow_engine.config import settings

router = APIRouter(tags=["health"])
_STARTED_AT = time()

class HealthResponse(BaseModel):
    status: str
    version: str
    uptime_seconds: float
    python: str
    platform: str
    ffmpeg: str
    data_dir: str

@router.get("/health", response_model=HealthResponse)
def health() -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        uptime_seconds=round(time() - _STARTED_AT, 3),
        python=sys.version.split()[0],
        platform=f"{platform.system().lower()}-{platform.machine()}",
        ffmpeg=settings.ffmpeg,
        data_dir=str(settings.data_dir),
    )

@router.get("/version")
def version() -> dict[str, str]:
    return {"version": __version__}
'@

Write-File 'engine\winnow_engine\models\__init__.py' @'
"""Pydantic models shared across the engine."""
'@

Write-File 'engine\winnow_engine\models\schemas.py' @'
from __future__ import annotations
from pydantic import BaseModel

class ErrorResponse(BaseModel):
    error: str
    detail: str | None = None
'@

Write-Host ""
Write-Host "Done. All Phase 1 files written." -ForegroundColor Green
Write-Host ""
Write-Host "Next steps:"
Write-Host "  1. cd engine; python -m venv .venv; .venv\Scripts\activate; pip install -e .[dev]"
Write-Host "  2. python -m winnow_engine        (leave running)"
Write-Host "  3. In another terminal: set WINNOW_DEV=1 && pnpm tauri dev"