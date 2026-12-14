from __future__ import annotations

import json
import httpx

from winnow_engine.models.clip import ClipSelectionOutput
from winnow_engine.models.transcript import Transcript
from winnow_engine.prompts.loader import load_prompt


def select_clips_openai_compatible(
    transcript: Transcript,
    *,
    api_key: str,
    base_url: str = "https://api.openai.com/v1",
    model: str = "gpt-4o-mini",
    target_clips: int = 10,
    min_seconds: int = 25,
    max_seconds: int = 90,
) -> ClipSelectionOutput:
    url = base_url.rstrip("/") + "/chat/completions"
    duration_sec = max(1.0, transcript.duration_ms / 1000.0)
    prompt = load_prompt(
        "clip_selection_v1",
        target_clips=target_clips,
        min_seconds=min_seconds,
        max_seconds=max_seconds,
        duration_sec=duration_sec,
        transcript=transcript.to_timestamped_text(),
    )
    schema_hint = json.dumps(ClipSelectionOutput.model_json_schema())
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    payload = {
        "model": model,
        "temperature": 0.3,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": f"Return valid JSON matching this JSON schema: {schema_hint}",
            },
            {"role": "user", "content": prompt},
        ],
    }

    with httpx.Client(timeout=120.0) as client:
        resp = client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()

    content = data["choices"][0]["message"]["content"]
    return ClipSelectionOutput.model_validate_json(content)
