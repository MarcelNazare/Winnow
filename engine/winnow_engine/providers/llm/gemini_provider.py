from __future__ import annotations

from google import genai
from google.genai import types

from winnow_engine.models.clip import ClipSelectionOutput
from winnow_engine.models.transcript import Transcript
from winnow_engine.prompts.loader import load_prompt

# JSON Schema keywords Google's types.Schema does not accept.
# Anything here is stripped from the wire schema before validation.
_GEMINI_UNSUPPORTED = {
    "exclusiveMinimum",
    "exclusiveMaximum",
    "multipleOf",
    "uniqueItems",
    "examples",
    "additionalProperties",
    "$schema",
}


def _inline_refs(schema: dict) -> dict:
    """Resolve $ref/$defs into a flat schema.

    Gemini's Schema does not follow $ref, and Pydantic v2 emits $defs for
    any nested model (like ClipCandidate inside ClipSelectionOutput).
    """
    defs = schema.get("$defs", {})

    def _resolve(node):
        if isinstance(node, dict):
            if "$ref" in node:
                ref_name = node["$ref"].rsplit("/", 1)[-1]
                target = defs.get(ref_name, {})
                siblings = {k: v for k, v in node.items() if k != "$ref"}
                return _resolve({**target, **siblings})
            return {k: _resolve(v) for k, v in node.items() if k != "$defs"}
        if isinstance(node, list):
            return [_resolve(x) for x in node]
        return node

    return _resolve(schema)


def _strip_unsupported(node):
    """Recursively remove JSON Schema keywords Gemini rejects."""
    if isinstance(node, dict):
        return {
            k: _strip_unsupported(v)
            for k, v in node.items()
            if k not in _GEMINI_UNSUPPORTED
        }
    if isinstance(node, list):
        return [_strip_unsupported(x) for x in node]
    return node


def _build_schema(model_cls) -> types.Schema:
    """Build a Gemini Schema from a Pydantic model class, safely."""
    raw = model_cls.model_json_schema()
    inlined = _inline_refs(raw)
    cleaned = _strip_unsupported(inlined)
    return types.Schema.model_validate(cleaned)


def select_clips_with_gemini(
    transcript: Transcript,
    *,
    api_key: str,
    model: str = "gemini-3.5-flash-lite",
    target_clips: int = 10,
    min_seconds: int = 25,
    max_seconds: int = 90,
) -> ClipSelectionOutput:
    if not api_key or api_key.startswith("AIza...your-key"):
        raise ValueError(
            "Gemini API key is not configured. Add your key in Settings -> API Keys (or GEMINI_API_KEY in .env)."
        )

    duration_sec = max(1.0, transcript.duration_ms / 1000.0)
    prompt = load_prompt(
        "clip_selection_v1",
        target_clips=target_clips,
        min_seconds=min_seconds,
        max_seconds=max_seconds,
        duration_sec=duration_sec,
        transcript=transcript.to_timestamped_text(),
    )

    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=_build_schema(ClipSelectionOutput),
            temperature=0.3,
        ),
    )

    if response.parsed is not None and isinstance(response.parsed, ClipSelectionOutput):
        return response.parsed

    if not response.text:
        raise RuntimeError("Gemini returned an empty response for clip selection")

    return ClipSelectionOutput.model_validate_json(response.text)