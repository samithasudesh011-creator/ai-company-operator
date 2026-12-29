import json
import os
import time

import httpx

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


class LLMError(Exception):
    pass


def model_name() -> str:
    return os.environ.get("GEMINI_MODEL_LITE") or "gemini-3.5-flash-lite"


def generate(system: str, user: str, schema: dict) -> tuple[dict, int, int]:
    """Returns (parsed JSON, input tokens, output tokens)."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise LLMError("GEMINI_API_KEY is missing in .env")
    body = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseSchema": schema,
            "maxOutputTokens": 2048,
        },
    }
    for attempt in (1, 2):
        try:
            res = httpx.post(URL.format(model_name()), json=body,
                             headers={"x-goog-api-key": key}, timeout=30)
        except httpx.HTTPError as e:
            raise LLMError(f"Gemini request failed: {type(e).__name__}") from e
        if res.status_code in (429, 503) and attempt == 1:
            time.sleep(20)
            continue
        if res.status_code != 200:
            raise LLMError(f"Gemini HTTP {res.status_code}: {res.text[:300]}")
        data = res.json()
        try:
            parts = data["candidates"][0]["content"]["parts"]
            parsed = json.loads("".join(p.get("text", "") for p in parts))
        except (KeyError, IndexError, ValueError) as e:
            raise LLMError("Gemini returned no usable JSON") from e
        usage = data.get("usageMetadata", {})
        tokens_out = usage.get("candidatesTokenCount", 0) + usage.get("thoughtsTokenCount", 0)
        return parsed, usage.get("promptTokenCount", 0), tokens_out
