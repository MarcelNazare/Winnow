@echo off
setlocal

echo Scaffolding Winnow...

REM ══════════════════════════════════════════════════════════════
REM  DIRECTORIES
REM ══════════════════════════════════════════════════════════════

REM Repo root
mkdir ".github\workflows" 2>nul
mkdir "docs\adr" 2>nul
mkdir "docs\packaging" 2>nul
mkdir "docs\prompts" 2>nul
mkdir "assets\icons" 2>nul
mkdir "assets\branding\caption-templates" 2>nul
mkdir "assets\sample" 2>nul

REM Tauri shell (Rust)
mkdir "src-tauri\capabilities" 2>nul
mkdir "src-tauri\icons" 2>nul
mkdir "src-tauri\binaries" 2>nul
mkdir "src-tauri\resources\ffmpeg" 2>nul
mkdir "src-tauri\resources\python-engine" 2>nul
mkdir "src-tauri\src\commands" 2>nul
mkdir "src-tauri\src\db\migrations" 2>nul

REM Frontend (React)
mkdir "src\components\layout" 2>nul
mkdir "src\components\onboarding" 2>nul
mkdir "src\components\project" 2>nul
mkdir "src\components\episode" 2>nul
mkdir "src\components\clips" 2>nul
mkdir "src\components\settings" 2>nul
mkdir "src\components\ui" 2>nul
mkdir "src\hooks" 2>nul
mkdir "src\lib" 2>nul
mkdir "src\stores" 2>nul
mkdir "src\types" 2>nul
mkdir "src\styles" 2>nul

REM Python engine (sidecar)
mkdir "engine\winnow_engine\api" 2>nul
mkdir "engine\winnow_engine\pipeline\stages" 2>nul
mkdir "engine\winnow_engine\providers\transcribe" 2>nul
mkdir "engine\winnow_engine\providers\llm" 2>nul
mkdir "engine\winnow_engine\providers\face" 2>nul
mkdir "engine\winnow_engine\providers\render" 2>nul
mkdir "engine\winnow_engine\ffmpeg" 2>nul
mkdir "engine\winnow_engine\captions" 2>nul
mkdir "engine\winnow_engine\models" 2>nul
mkdir "engine\winnow_engine\prompts" 2>nul
mkdir "engine\winnow_engine\utils" 2>nul
mkdir "engine\tests\unit" 2>nul
mkdir "engine\tests\integration" 2>nul
mkdir "engine\tests\fixtures" 2>nul
mkdir "engine\scripts" 2>nul
mkdir "engine\packaging" 2>nul

REM Scripts / tests / docker / examples
mkdir "scripts" 2>nul
mkdir "tests\e2e" 2>nul
mkdir "docker\ci" 2>nul
mkdir "examples\projects\demo-project" 2>nul

REM ══════════════════════════════════════════════════════════════
REM  FILES  (created empty — you'll fill them in)
REM ══════════════════════════════════════════════════════════════

REM Root
type nul > ".gitignore"
type nul > ".editorconfig"
type nul > "README.md"
type nul > "LICENSE"
type nul > "CONTRIBUTING.md"
type nul > "CHANGELOG.md"
type nul > ".env.example"
type nul > "package.json"
type nul > "pnpm-workspace.yaml"

REM .github/workflows
type nul > ".github\workflows\ci.yml"
type nul > ".github\workflows\release-macos.yml"
type nul > ".github\workflows\release-windows.yml"
type nul > ".github\workflows\release-linux.yml"

REM docs
type nul > "docs\architecture.md"
type nul > "docs\api.md"
type nul > "docs\adr\0001-tauri-over-electron.md"
type nul > "docs\adr\0002-python-sidecar-pattern.md"
type nul > "docs\adr\0003-ffmpeg-lgpl-bundling.md"
type nul > "docs\adr\0004-video-playback-plugin.md"
type nul > "docs\packaging\macos-notarization.md"
type nul > "docs\packaging\windows-signing.md"
type nul > "docs\packaging\pyinstaller-onedir.md"
type nul > "docs\prompts\clip-selection.md"

REM assets
type nul > "assets\icons\icon.png"
type nul > "assets\branding\logo.svg"
type nul > "assets\branding\wordmark.svg"
type nul > "assets\branding\caption-templates\founder.ass"
type nul > "assets\branding\caption-templates\minimal.ass"
type nul > "assets\sample\demo-episode-30s.mp4"

REM src-tauri
type nul > "src-tauri\Cargo.toml"
type nul > "src-tauri\build.rs"
type nul > "src-tauri\tauri.conf.json"
type nul > "src-tauri\capabilities\default.json"
type nul > "src-tauri\binaries\.gitkeep"
type nul > "src-tauri\resources\ffmpeg\.gitkeep"
type nul > "src-tauri\resources\python-engine\.gitkeep"
type nul > "src-tauri\src\main.rs"
type nul > "src-tauri\src\lib.rs"
type nul > "src-tauri\src\sidecar.rs"
type nul > "src-tauri\src\commands\mod.rs"
type nul > "src-tauri\src\commands\project.rs"
type nul > "src-tauri\src\commands\media.rs"
type nul > "src-tauri\src\commands\render.rs"
type nul > "src-tauri\src\commands\settings.rs"
type nul > "src-tauri\src\commands\updates.rs"
type nul > "src-tauri\src\state.rs"
type nul > "src-tauri\src\db\mod.rs"
type nul > "src-tauri\src\db\schema.sql"
type nul > "src-tauri\src\db\migrations\001_init.sql"
type nul > "src-tauri\src\events.rs"
type nul > "src-tauri\src\error.rs"
type nul > "src-tauri\src\paths.rs"

REM src (frontend)
type nul > "src\index.html"
type nul > "src\main.tsx"
type nul > "src\App.tsx"
type nul > "src\vite.config.ts"
type nul > "src\tsconfig.json"
type nul > "src\tailwind.config.ts"
type nul > "src\components\layout\TitleBar.tsx"
type nul > "src\components\layout\Sidebar.tsx"
type nul > "src\components\layout\StatusBar.tsx"
type nul > "src\components\onboarding\Welcome.tsx"
type nul > "src\components\onboarding\FirstRun.tsx"
type nul > "src\components\onboarding\DemoEpisode.tsx"
type nul > "src\components\project\ProjectList.tsx"
type nul > "src\components\project\ProjectCreate.tsx"
type nul > "src\components\project\ProjectHeader.tsx"
type nul > "src\components\episode\EpisodeDropzone.tsx"
type nul > "src\components\episode\VideoPlayer.tsx"
type nul > "src\components\episode\TranscriptPanel.tsx"
type nul > "src\components\episode\PipelineStatus.tsx"
type nul > "src\components\clips\ClipList.tsx"
type nul > "src\components\clips\ClipCard.tsx"
type nul > "src\components\clips\ClipEditor.tsx"
type nul > "src\components\clips\CropPreview.tsx"
type nul > "src\components\clips\ExportDialog.tsx"
type nul > "src\components\settings\Settings.tsx"
type nul > "src\components\settings\ApiKeys.tsx"
type nul > "src\components\settings\Models.tsx"
type nul > "src\components\settings\BrandKit.tsx"
type nul > "src\components\ui\Button.tsx"
type nul > "src\components\ui\Dialog.tsx"
type nul > "src\components\ui\Progress.tsx"
type nul > "src\components\ui\Toast.tsx"
type nul > "src\hooks\useSidecar.ts"
type nul > "src\hooks\useJob.ts"
type nul > "src\hooks\useProject.ts"
type nul > "src\hooks\useVideoPlayer.ts"
type nul > "src\hooks\useTauriCommand.ts"
type nul > "src\lib\api.ts"
type nul > "src\lib\tauri.ts"
type nul > "src\lib\ws.ts"
type nul > "src\lib\format.ts"
type nul > "src\stores\projectStore.ts"
type nul > "src\stores\jobStore.ts"
type nul > "src\stores\settingsStore.ts"
type nul > "src\types\api.ts"
type nul > "src\types\project.ts"
type nul > "src\types\clip.ts"
type nul > "src\styles\globals.css"
type nul > "src\styles\tokens.css"

REM engine (Python)
type nul > "engine\pyproject.toml"
type nul > "engine\README.md"
type nul > "engine\winnow_engine\__init__.py"
type nul > "engine\winnow_engine\__main__.py"
type nul > "engine\winnow_engine\app.py"
type nul > "engine\winnow_engine\config.py"
type nul > "engine\winnow_engine\logging.py"
type nul > "engine\winnow_engine\api\__init__.py"
type nul > "engine\winnow_engine\api\routes_health.py"
type nul > "engine\winnow_engine\api\routes_probe.py"
type nul > "engine\winnow_engine\api\routes_transcribe.py"
type nul > "engine\winnow_engine\api\routes_select.py"
type nul > "engine\winnow_engine\api\routes_render.py"
type nul > "engine\winnow_engine\api\ws_jobs.py"
type nul > "engine\winnow_engine\pipeline\__init__.py"
type nul > "engine\winnow_engine\pipeline\orchestrator.py"
type nul > "engine\winnow_engine\pipeline\job.py"
type nul > "engine\winnow_engine\pipeline\stages\probe.py"
type nul > "engine\winnow_engine\pipeline\stages\extract_audio.py"
type nul > "engine\winnow_engine\pipeline\stages\transcribe.py"
type nul > "engine\winnow_engine\pipeline\stages\structure.py"
type nul > "engine\winnow_engine\pipeline\stages\select_clips.py"
type nul > "engine\winnow_engine\pipeline\stages\snap_bounds.py"
type nul > "engine\winnow_engine\pipeline\stages\track_faces.py"
type nul > "engine\winnow_engine\pipeline\stages\captions.py"
type nul > "engine\winnow_engine\pipeline\stages\render.py"
type nul > "engine\winnow_engine\providers\__init__.py"
type nul > "engine\winnow_engine\providers\base.py"
type nul > "engine\winnow_engine\providers\transcribe\__init__.py"
type nul > "engine\winnow_engine\providers\transcribe\base.py"
type nul > "engine\winnow_engine\providers\transcribe\faster_whisper.py"
type nul > "engine\winnow_engine\providers\transcribe\whisper_cpp.py"
type nul > "engine\winnow_engine\providers\llm\__init__.py"
type nul > "engine\winnow_engine\providers\llm\base.py"
type nul > "engine\winnow_engine\providers\llm\openai.py"
type nul > "engine\winnow_engine\providers\llm\anthropic.py"
type nul > "engine\winnow_engine\providers\llm\llama_cpp.py"
type nul > "engine\winnow_engine\providers\face\__init__.py"
type nul > "engine\winnow_engine\providers\face\base.py"
type nul > "engine\winnow_engine\providers\face\mediapipe.py"
type nul > "engine\winnow_engine\providers\render\__init__.py"
type nul > "engine\winnow_engine\providers\render\base.py"
type nul > "engine\winnow_engine\providers\render\ffmpeg.py"
type nul > "engine\winnow_engine\ffmpeg\__init__.py"
type nul > "engine\winnow_engine\ffmpeg\locator.py"
type nul > "engine\winnow_engine\ffmpeg\commands.py"
type nul > "engine\winnow_engine\ffmpeg\runner.py"
type nul > "engine\winnow_engine\ffmpeg\ffprobe.py"
type nul > "engine\winnow_engine\captions\__init__.py"
type nul > "engine\winnow_engine\captions\ass_writer.py"
type nul > "engine\winnow_engine\captions\srt_writer.py"
type nul > "engine\winnow_engine\captions\styles.py"
type nul > "engine\winnow_engine\models\__init__.py"
type nul > "engine\winnow_engine\models\schemas.py"
type nul > "engine\winnow_engine\models\clip.py"
type nul > "engine\winnow_engine\models\transcript.py"
type nul > "engine\winnow_engine\prompts\clip_selection_v1.txt"
type nul > "engine\winnow_engine\prompts\loader.py"
type nul > "engine\winnow_engine\utils\__init__.py"
type nul > "engine\winnow_engine\utils\timecode.py"
type nul > "engine\winnow_engine\utils\paths.py"
type nul > "engine\winnow_engine\utils\hashing.py"
type nul > "engine\tests\conftest.py"
type nul > "engine\tests\unit\test_ffmpeg_commands.py"
type nul > "engine\tests\unit\test_snap_bounds.py"
type nul > "engine\tests\unit\test_ass_writer.py"
type nul > "engine\tests\unit\test_timecode.py"
type nul > "engine\tests\integration\test_pipeline_demo.py"
type nul > "engine\tests\integration\test_api_contract.py"
type nul > "engine\tests\fixtures\transcript_small.json"
type nul > "engine\tests\fixtures\clip_selection_response.json"
type nul > "engine\scripts\build_sidecar.py"
type nul > "engine\scripts\download_models.py"
type nul > "engine\scripts\generate_openapi.py"
type nul > "engine\packaging\winnow_engine.spec"
type nul > "engine\packaging\entrypoint.py"
type nul > "engine\packaging\requirements-bundle.txt"

REM scripts
type nul > "scripts\dev.sh"
type nul > "scripts\build.sh"
type nul > "scripts\build-ffmpeg.sh"
type nul > "scripts\download-whisper-model.sh"
type nul > "scripts\sign-macos.sh"
type nul > "scripts\sign-windows.ps1"
type nul > "scripts\clean.sh"

REM tests (e2e)
type nul > "tests\playwright.config.ts"
type nul > "tests\e2e\onboarding.spec.ts"
type nul > "tests\e2e\first-clip.spec.ts"
type nul > "tests\e2e\export.spec.ts"

REM docker
type nul > "docker\ci\Dockerfile.linux"
type nul > "docker\ci\Dockerfile.macos-cross"

REM examples
type nul > "examples\projects\demo-project\project.json"

echo.
echo Done. Winnow project scaffolded.
endlocal