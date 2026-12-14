# PyInstaller Onedir Sidecar Packaging

In production builds, `src-tauri/src/sidecar.rs` expects the Python sidecar executable at:

- Windows: `resources/python-engine/winnow-engine.exe`
- macOS / Linux: `resources/python-engine/winnow-engine`

Build steps (see `engine/packaging/winnow_engine.spec` and `engine/scripts/build_sidecar.py`):

1. Install bundle dependencies inside `engine/.venv`.
2. Build the onedir PyInstaller bundle targeting `engine/packaging/entrypoint.py`.
3. Copy the resulting directory into `src-tauri/resources/python-engine/` before running `pnpm tauri build`.
