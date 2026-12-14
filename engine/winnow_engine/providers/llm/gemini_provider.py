from __future__ import annotations

from google import genai
from google.genai import types

from winnow_engine.models.clip import ClipSelectionOutput
from winnow_engine.models.transcript import Transcript
from winnow_engine.prompts.loader import load_prompt


def select_clips_with_gemini(
    transcript: Transcript,
    *,
    api_key: str,
    model: str = "gemini-2.5-flash",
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
            response_schema=ClipSelectionOutput,
            temperature=0.3,
        ),
    )

    if response.parsed is not None and isinstance(response.parsed, ClipSelectionOutput):
        return response.parsed

    if not response.text:
        raise RuntimeError("Gemini returned an empty response for clip selection")

    return ClipSelectionOutput.model_validate_json(response.text)
