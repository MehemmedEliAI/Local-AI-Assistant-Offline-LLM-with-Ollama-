from pathlib import Path
from typing import Any, Dict, Iterable, List

from fastapi import FastAPI
from fastapi.responses import FileResponse, JSONResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ollama_client import OllamaError, stream_chat
from settings import settings


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = FastAPI(title="Local Offline AI Assistant")


class ChatMessage(BaseModel):
    role: str
    content: str


class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    model: str | None = None


@app.get("/health")
async def health() -> JSONResponse:
    """
    Simple health check endpoint to verify that the FastAPI app is running.
    """
    return JSONResponse({"status": "ok"})


@app.post("/api/chat")
async def api_chat(body: ChatRequest) -> StreamingResponse:
    """
    Stream chat completions from the local Ollama model.

    The client sends an array of messages (role/content). We augment it with
    a system prompt server-side and stream the assistant's response text
    back to the browser as it is generated.
    """

    raw_messages: List[Dict[str, Any]] = [
        {"role": msg.role, "content": msg.content} for msg in body.messages
    ]
    model = body.model or settings.model

    def event_stream() -> Iterable[bytes]:
        try:
            full_response = ""
            for chunk in stream_chat(model=model, messages=raw_messages):
                full_response += chunk
                yield chunk.encode("utf-8")

            # Optionally persist the full conversation plus assistant reply
            try:
                settings.conversations_dir.mkdir(parents=True, exist_ok=True)
                import json
                import time

                payload = {
                    "model": model,
                    "messages": raw_messages,
                    "assistant": full_response,
                    "timestamp": time.time(),
                }
                filename = settings.conversations_dir / f"conversation_{int(payload['timestamp'])}.json"
                filename.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
            except Exception:
                # Persistence is best-effort; ignore errors to not break streaming.
                pass

        except OllamaError as exc:
            error_text = f"[ERROR] {exc}"
            yield error_text.encode("utf-8")

    return StreamingResponse(event_stream(), media_type="text/plain; charset=utf-8")


@app.get("/")
async def index() -> FileResponse:
    """
    Serve the main chat UI HTML page.
    """
    index_path = STATIC_DIR / "index.html"
    return FileResponse(index_path)


if STATIC_DIR.exists():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")

