# Clip Selection Prompt (`clip_selection_v1.txt`)

Prompt source: [`engine/winnow_engine/prompts/clip_selection_v1.txt`](../../engine/winnow_engine/prompts/clip_selection_v1.txt)

## Design Goal

Winnow optimizes for **B2B founder authority**, not generic virality. The prompt asks:
> *Will a founder, buyer, or operator watch this and think "this person knows what they're talking about — I should reach out"?*

## Selection Criteria

1. **Contrarian or sharp takes** — challenging industry consensus with concrete reasoning.
2. **Client stories & proof** — specific engagements, metrics, mistakes, or turning points.
3. **Actionable frameworks** — clear mental models or diagnostic steps.
4. **Self-contained completeness** — makes sense without surrounding context.
5. **Clean entry and exit** — strong opening thought and clear conclusion.

## Structured Output Contract

Parsed directly via Pydantic (`ClipSelectionOutput` in `winnow_engine/models/clip.py`):

- `title`: Concise internal label (4–8 words)
- `hook`: Opening hook for LinkedIn post / video overlay
- `reason`: Why this moment builds B2B authority
- `cta`: Suggested LinkedIn post copy + non-pushy CTA
- `score`: `0–100` inbound authority potential (used to rank clips `#1..#N`)
- `start_sec` / `end_sec`: Candidate timestamps refined afterwards by `snap_clip_bounds`
