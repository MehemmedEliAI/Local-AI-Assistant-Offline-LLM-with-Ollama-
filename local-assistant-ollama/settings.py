from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent

# Load optional .env file next to this script
load_dotenv(BASE_DIR / ".env")


DEFAULT_SYSTEM_PROMPT = (
    "You are an offline local AI assistant running entirely on the user's own machine. "
    "You never call external network services. Be concise, helpful, and safe. "
    "If a task would normally require the internet, explain how the user could do it "
    "themselves instead of attempting to access it."
)


@dataclass
class Settings:
    """
    Simple settings container with environment-variable overrides.
    """

    ollama_base_url: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    model: str = os.getenv("OLLAMA_MODEL", "llama3.2")
    system_prompt: str = os.getenv("SYSTEM_PROMPT", DEFAULT_SYSTEM_PROMPT)

    max_tokens: int = int(os.getenv("MAX_TOKENS", "512"))
    temperature: float = float(os.getenv("TEMPERATURE", "0.4"))

    # Where to persist conversation logs (local JSON files)
    conversations_dir: Path = BASE_DIR / "conversations"


settings = Settings()

