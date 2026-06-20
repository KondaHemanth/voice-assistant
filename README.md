# Voice AI Chatbot

A voice-in/voice-out chatbot with streaming TTS, MCP tool support, and a React web UI. Speak or type, and the assistant responds with natural speech.

## Features

- **Voice input** — Hold-to-record via microphone, transcribed locally with Whisper
- **Text input** — Type as an alternative to voice
- **Speech output** — Real-time TTS using Kokoro
- **Tool calling** — Extend the assistant with custom tools via the MCP protocol
- **Web UI** — React frontend served by a FastAPI backend
- **CLI** — Terminal-based push-to-talk interface

## Architecture

```
main.py                  CLI entry point (push-to-talk)
backend/server.py        FastAPI backend for the web UI
frontend/                React + Vite web UI
utils/
  tools/mcp_client.py    Async MCP client manager
  tools/registry.py      Local + MCP tool registry
  voice.py               Audio capture + Whisper transcription
```

## Prerequisites

- Python 3.10+
- [Ollama](https://ollama.ai) running locally with a model (e.g., `qwen3.5:2b`)
- Node.js 18+ (for the frontend)

## Quick Start

### 1. Python setup

```bash
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
# .venv\Scripts\activate     # Windows
pip install -r requirements.txt
```

### 2. Run the CLI

```bash
python main.py
```

Press and hold Enter to record, release to transcribe. Ctrl+C stops the current response; press again to exit.

### 3. Run the web UI

Terminal 1 — backend:

```bash
python -m backend.server
```

Terminal 2 — frontend:

```bash
cd frontend && npm install && npm run dev
```

Open `http://localhost:5173` in your browser.

## MCP Tools

Edit `mcp_servers.json` to connect the assistant to external tools via the [Model Context Protocol](https://modelcontextprotocol.io). The assistant will automatically discover and use registered tools.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | FastAPI + Uvicorn |
| Frontend | React 18, TypeScript, Vite |
| STT | faster-whisper (tiny) |
| LLM | Ollama (langchain-ollama) |
| TTS | Kokoro |
| MCP | Python MCP SDK |
