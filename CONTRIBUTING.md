# Contributing to Winnow

## Development Setup

1. **Python engine**:
   ```bash
   cd engine
   uv sync --extra dev
   uv run python -m winnow_engine
   ```
2. **Frontend / Tauri**:
   ```bash
   pnpm install
   pnpm dev
   # or with Tauri window:
   WINNOW_DEV=1 pnpm tauri dev
   ```

## Checks Before Submitting

```bash
# Python tests & lint
cd engine
uv run pytest -v
uv run ruff check winnow_engine tests

# Frontend type-check & build
pnpm build
```
