# Local Offline AI Assistant (Ollama + FastAPI)

This project is a **local-only AI assistant** that runs entirely on your machine using **Ollama** and a small language model (e.g. `llama3.2`).  
It provides a simple web UI in your browser to chat with the model.

---

## 1. Prerequisites

- **Python** 3.10 or newer installed and on your PATH.
- **Ollama** installed and running on your machine.

### Install Ollama

1. Download and install Ollama from the official website (`https://ollama.com`).
2. After installation, ensure the Ollama daemon is running (usually it starts automatically).

### Pull a small model

Open a terminal and run:

```bash
ollama pull llama3.2
```

You can replace `llama3.2` with another small model if you prefer.

---

## 2. Set up the Python environment

Open a terminal in the `local-assistant-ollama` directory and run:

```bash
# (Optional but recommended) create a virtual environment
python -m venv .venv

# Activate the virtual environment (PowerShell)
.venv\Scripts\Activate.ps1

# Or, Command Prompt:
.venv\Scripts\activate.bat

# Install dependencies
pip install --upgrade pip
pip install -r requirements.txt
```

---

## 3. Quick check: verify Ollama API from Python

Once Ollama is running and the model is pulled, you can run this quick check to verify the API is reachable:

```bash
python check_ollama.py
```

If everything is set up correctly, you should see a short response printed from the model.

---

## 4. Run the web server

From inside the activated virtual environment and project directory:

```bash
uvicorn main:app --reload --port 8000
```

Then open your browser and navigate to:

```text
http://localhost:8000
```

You should see the chat UI. Type a message and send it to start chatting with the local model.

---

## 5. Configuration

Basic configuration (model name, system prompt, and generation parameters) is defined in `settings.py` and can be overridden via environment variables. See `.env.example` for commonly used variables.

---

## 6. Project structure (after initial implementation)

```text
local-assistant-ollama/
  main.py              # FastAPI app (backend)
  ollama_client.py     # Ollama HTTP client wrapper
  settings.py          # Configuration and system prompt
  requirements.txt
  README.md
  .env.example         # Example environment variable overrides
  static/
    index.html         # Chat UI
    app.js
    styles.css
  conversations/       # (Created at runtime) saved conversation logs
```

---

## 7. Notes

- Everything is designed to run **fully offline** once Ollama and the model are installed.
- The backend only talks to `http://localhost:11434` (the Ollama daemon).
- No external APIs or remote logging are used.

