from __future__ import annotations

import json
from typing import Iterable, List, Dict, Any

import requests

from settings import settings


class OllamaError(RuntimeError):
    pass


def _build_chat_payload(model: str, messages: List[Dict[str, Any]]) -> Dict[str, Any]:
    """
    Build request payload for Ollama's /api/chat endpoint.
    """
    # Ensure there is a system message at the start; if the client already
    # provided one, do not duplicate it.
    if not messages or messages[0].get("role") != "system":
        messages = [
            {"role": "system", "content": settings.system_prompt},
            *messages,
        ]

    return {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {
            "temperature": settings.temperature,
            "num_predict": settings.max_tokens,
        },
    }


def stream_chat(model: str, messages: List[Dict[str, Any]]) -> Iterable[str]:
    """
    Stream assistant output text chunks from Ollama.

    Uses the legacy `/api/chat` streaming interface, which returns a stream
    of JSON lines. Each line contains a `message` object with incremental
    `content` as the model generates text.
    """
    url = f"{settings.ollama_base_url.rstrip('/')}/api/chat"
    payload = _build_chat_payload(model=model, messages=messages)

    try:
        resp = requests.post(url, json=payload, stream=True, timeout=None)
    except requests.exceptions.ConnectionError as exc:
        raise OllamaError(
            "Could not connect to Ollama. Is the Ollama daemon running?"
        ) from exc
    except Exception as exc:  # pragma: no cover - defensive
        raise OllamaError(f"Unexpected error while talking to Ollama: {exc}") from exc

    if resp.status_code != 200:
        # Try to read text for diagnostics
        body = resp.text
        raise OllamaError(
            f"Ollama API returned HTTP {resp.status_code}: {body[:300]}"
        )

    for line in resp.iter_lines(decode_unicode=True):
        if not line:
            continue
        try:
            data = json.loads(line)
        except json.JSONDecodeError:
            # If we get a non-JSON line, just skip it.
            continue

        # When the stream is finished, Ollama sends `done: true`.
        if data.get("done"):
            break

        message = data.get("message") or {}
        content = message.get("content")
        if content:
            yield content

