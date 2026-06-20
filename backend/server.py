import os
import sys
import tempfile
import threading
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import numpy as np
import soundfile as sf
import uvicorn
from fastapi import FastAPI, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from faster_whisper import WhisperModel
from kokoro import KPipeline
from langchain_ollama import ChatOllama

from utils.tools.mcp_client import MCPClientManager
from utils.tools.registry import ToolRegistry

app = FastAPI(title="Voice AI Chatbot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

whisper: WhisperModel | None = None
pipeline: KPipeline | None = None
ollama: ChatOllama | None = None
registry: ToolRegistry | None = None
tool_names: list[str] = []
mcp_client: MCPClientManager | None = None
AUDIO_DIR = Path(__file__).parent / "audio_cache"
AUDIO_DIR.mkdir(exist_ok=True)

_cancel_event = threading.Event()


def search_tool(query: str) -> str:
    return f"Search results for '{query}'"


@app.on_event("startup")
async def startup():
    global whisper, pipeline, ollama, registry, tool_names, mcp_client

    whisper = WhisperModel("tiny", device="cpu", compute_type="float32")
    pipeline = KPipeline(lang_code='a')

    config_path = str(Path(__file__).resolve().parent.parent / "mcp_servers.json")
    mcp_client = MCPClientManager(config_path)
    mcp_client.start()

    registry = ToolRegistry()
    registry.register_local(
        "search_tool", search_tool, "Search for information on the web"
    )
    try:
        registry.register_mcp_tools(mcp_client)
    except Exception as e:
        print(f"Warning: Could not register MCP tools: {e}")

    tool_names = registry.get_tool_names()
    all_tools = registry.get_all_tools()

    ollama = ChatOllama(
        model='qwen3.5:2b',
        base_url="http://localhost:11434",
        reasoning=False,
    ).bind_tools(all_tools)


@app.post("/api/cancel")
async def cancel():
    _cancel_event.set()
    return {"status": "cancelled"}


@app.post("/api/process-audio")
async def process_audio(file: UploadFile = File(...)):
    if whisper is None or ollama is None or pipeline is None:
        return JSONResponse({"error": "Server not ready"}, status_code=503)

    _cancel_event.clear()

    suffix = Path(file.filename or "audio.wav").suffix or ".wav"
    tmp = tempfile.NamedTemporaryFile(suffix=suffix, delete=False)
    content = await file.read()
    tmp.write(content)
    tmp.close()

    try:
        segments, _ = whisper.transcribe(tmp.name, beam_size=5, language="en")
        user_text = " ".join(s.text for s in segments)
    except Exception as e:
        os.unlink(tmp.name)
        return JSONResponse({"error": f"Transcription failed: {e}"}, status_code=400)

    os.unlink(tmp.name)

    if not user_text.strip():
        return JSONResponse({"user_text": "", "response_text": "", "audio_url": ""})

    response_text = ""
    cancelled = False
    for chunk in ollama.stream(user_text):
        if _cancel_event.is_set():
            cancelled = True
            break
        if chunk.tool_calls:
            for tc in chunk.tool_calls:
                name = tc.get('name')
                args = tc.get('args', {})
                if name in tool_names:
                    result = registry.call_tool(name, **args)
                    response_text += f" {result} "
        elif chunk.content:
            response_text += chunk.content

    audio_filename = ""
    if not cancelled:
        audio_filename = f"{uuid.uuid4()}.wav"
        audio_path = AUDIO_DIR / audio_filename
        try:
            audio_chunks = []
            for _, _, audio in pipeline(response_text, voice='am_michael', speed=1.0):
                if _cancel_event.is_set():
                    cancelled = True
                    break
                audio_chunks.append(audio)
            if audio_chunks:
                full_audio = np.concatenate(audio_chunks)
                sf.write(str(audio_path), full_audio, 24000)
        except Exception as e:
            print(f"TTS generation failed: {e}")

    return {
        "user_text": user_text,
        "response_text": response_text,
        "audio_url": f"/api/audio/{audio_filename}",
        "cancelled": cancelled,
    }


@app.post("/api/process-text")
async def process_text(text: str = Form(...)):
    if ollama is None or pipeline is None:
        return JSONResponse({"error": "Server not ready"}, status_code=503)

    _cancel_event.clear()

    response_text = ""
    cancelled = False
    for chunk in ollama.stream(text):
        if _cancel_event.is_set():
            cancelled = True
            break
        if chunk.tool_calls:
            for tc in chunk.tool_calls:
                name = tc.get('name')
                args = tc.get('args', {})
                if name in tool_names:
                    result = registry.call_tool(name, **args)
                    response_text += f" {result} "
        elif chunk.content:
            response_text += chunk.content

    audio_filename = ""
    if not cancelled:
        audio_filename = f"{uuid.uuid4()}.wav"
        audio_path = AUDIO_DIR / audio_filename
        try:
            audio_chunks = []
            for _, _, audio in pipeline(response_text, voice='am_michael', speed=1.0):
                if _cancel_event.is_set():
                    cancelled = True
                    break
                audio_chunks.append(audio)
            if audio_chunks:
                full_audio = np.concatenate(audio_chunks)
                sf.write(str(audio_path), full_audio, 24000)
        except Exception as e:
            print(f"TTS generation failed: {e}")

    return {
        "response_text": response_text,
        "audio_url": f"/api/audio/{audio_filename}",
        "cancelled": cancelled,
    }


@app.get("/api/audio/{filename}")
async def get_audio(filename: str):
    audio_path = AUDIO_DIR / filename
    if audio_path.exists():
        return FileResponse(str(audio_path), media_type="audio/wav")
    return JSONResponse({"error": "File not found"}, status_code=404)


@app.on_event("shutdown")
async def shutdown():
    if mcp_client:
        mcp_client.cleanup()


if __name__ == "__main__":
    uvicorn.run("backend.server:app", host="0.0.0.0", port=8000, reload=True)
