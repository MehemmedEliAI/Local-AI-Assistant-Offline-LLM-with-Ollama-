import json
import sys

import requests


def main() -> None:
    """
    Minimal sanity check that the local Ollama HTTP API is reachable
    and a small model (e.g. `llama3.2`) can generate a short response.
    """
    base_url = "http://localhost:11434"
    model = "llama3.2"

    payload = {
        "model": model,
        "prompt": "Say hello in one short sentence.",
        "stream": False,
    }

    try:
        resp = requests.post(f"{base_url}/api/generate", json=payload, timeout=60)
    except requests.exceptions.ConnectionError:
        print("Could not connect to Ollama at http://localhost:11434. Is it running?", file=sys.stderr)
        sys.exit(1)
    except Exception as exc:  # pragma: no cover - defensive
        print(f"Unexpected error talking to Ollama: {exc}", file=sys.stderr)
        sys.exit(1)

    if resp.status_code != 200:
        print(f"Ollama API returned HTTP {resp.status_code}: {resp.text}", file=sys.stderr)
        sys.exit(1)

    try:
        data = resp.json()
    except json.JSONDecodeError:
        print("Received non-JSON response from Ollama:", file=sys.stderr)
        print(resp.text)
        sys.exit(1)

    output = data.get("response") or data.get("output") or ""
    print("Ollama test response:")
    print(output.strip())


if __name__ == "__main__":
    main()

