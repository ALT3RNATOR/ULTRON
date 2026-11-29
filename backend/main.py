"""FastAPI bridge for the ULTRON dashboard and local voice engine."""

from __future__ import annotations

import asyncio
import ipaddress
import logging
import os
import signal
import threading
from datetime import datetime
from pathlib import Path
import sys
from typing import Any
from typing import Literal
from urllib.parse import urlsplit

import psutil
from dotenv import set_key
from fastapi import FastAPI, HTTPException, Request, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
FRONTEND_BUILD = ROOT / "frontend" / "dist"
FRONTEND_DIR = FRONTEND_BUILD if (FRONTEND_BUILD / "index.html").is_file() else ROOT / "frontend"
sys.path.insert(0, str(ROOT))
from voice_assistant import UltronVoiceAssistant, voice_settings_from_env  # noqa: E402

logging.basicConfig(level=logging.INFO)
log = logging.getLogger("ultron")
app = FastAPI(title="ULTRON", version="2.0")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")
clients: set[WebSocket] = set()
clients_lock = asyncio.Lock()
assistant: UltronVoiceAssistant | None = None
assistant_lock = threading.Lock()
voice_task: asyncio.Task | None = None
session_epoch = 0
state = "initializing"
settings_lock = threading.Lock()


class VoiceSettings(BaseModel):
    voice: Literal["am_onyx", "am_adam", "am_michael", "af_heart", "af_bella", "af_nicole", "af_sarah"]
    speed: float = Field(ge=0.7, le=1.5)
    pitch: float = Field(ge=-6, le=6)
    metallic: float = Field(ge=0, le=2)
    modulation_depth: float = Field(ge=0, le=0.5)
    modulation_rate: float = Field(ge=5, le=60)
    saturation: float = Field(ge=1, le=4)
    brightness: float = Field(ge=3000, le=12000)
    output_level: float = Field(ge=0.3, le=1)


class ApiKeyPayload(BaseModel):
    api_key: str = Field(min_length=10, max_length=512)


def require_local_same_origin(request: Request) -> None:
    try:
        client_ip = ipaddress.ip_address(request.client.host if request.client else "")
    except ValueError:
        raise HTTPException(status_code=403, detail="Settings can only be changed locally.") from None
    if not client_ip.is_loopback:
        raise HTTPException(status_code=403, detail="Settings can only be changed locally.")

    origin = request.headers.get("origin")
    if not origin:
        raise HTTPException(status_code=403, detail="A same-origin request is required.")
    source = urlsplit(origin)
    if (
        source.scheme != request.url.scheme
        or (source.hostname or "").lower() != (request.url.hostname or "").lower()
        or source.port != request.url.port
    ):
        raise HTTPException(status_code=403, detail="A same-origin request is required.")


def get_assistant() -> UltronVoiceAssistant:
    global assistant
    with assistant_lock:
        if assistant is None:
            assistant = UltronVoiceAssistant()
        return assistant


async def broadcast(event: dict[str, Any]) -> None:
    async with clients_lock:
        sockets = list(clients)
    stale = []
    for socket in sockets:
        try:
            await socket.send_json(event)
        except Exception:
            stale.append(socket)
    if stale:
        async with clients_lock:
            clients.difference_update(stale)


def timestamp() -> str:
    return datetime.now().astimezone().strftime("%H:%M:%S")


async def set_state(new_state: str) -> None:
    global state
    state = new_state
    await broadcast({"type": "voice_state", "state": new_state})


def audio_level_publisher(loop: asyncio.AbstractEventLoop):
    def publish(level: float) -> None:
        asyncio.run_coroutine_threadsafe(broadcast({"type": "audio_level", "level": level}), loop)
    return publish


def system_stats() -> dict[str, Any]:
    memory = psutil.virtual_memory()
    try:
        import pynvml
        pynvml.nvmlInit()
        handle = pynvml.nvmlDeviceGetHandleByIndex(0)
        gpu_name = pynvml.nvmlDeviceGetName(handle)
        if isinstance(gpu_name, bytes):
            gpu_name = gpu_name.decode(errors="replace")
        gpu_util = pynvml.nvmlDeviceGetUtilizationRates(handle).gpu
        gpu_mem = pynvml.nvmlDeviceGetMemoryInfo(handle)
        gpu = {"name": gpu_name, "percent": int(gpu_util), "used": gpu_mem.used, "total": gpu_mem.total}
    except Exception:
        gpu = {"name": "UNAVAILABLE", "percent": None, "used": None, "total": None}
    return {
        "cpu": psutil.cpu_percent(interval=None),
        "cpu_name": platform_processor(),
        "cores": psutil.cpu_count(logical=True),
        "ram": memory.percent,
        "ram_used": round(memory.used / (1024**3), 1),
        "ram_total": round(memory.total / (1024**3), 1),
        "gpu": gpu,
    }


def platform_processor() -> str:
    import platform
    return platform.processor() or platform.machine() or "PROCESSOR"


@app.get("/")
async def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html")


@app.get("/particle-field.html")
async def particle_field() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "particle-field.html")


@app.get("/api/status")
async def status() -> dict[str, Any]:
    engine = "ready" if os.getenv("GEMINI_API_KEY", "").strip() not in {"", "your_gemini_api_key_here"} else "configuration_required"
    return {"status": state, "engine": engine}


@app.get("/api/settings")
async def read_settings() -> dict[str, Any]:
    settings = assistant.voice_settings.copy() if assistant is not None else voice_settings_from_env()
    return {
        "voice": settings,
        "api_key_configured": os.getenv("GEMINI_API_KEY", "").strip() not in {"", "your_gemini_api_key_here"},
    }


@app.put("/api/settings/voice")
async def save_voice_settings(payload: VoiceSettings, request: Request) -> dict[str, Any]:
    require_local_same_origin(request)
    settings = payload.model_dump()
    env_names = {
        "voice": "ULTRON_TTS_VOICE",
        "speed": "ULTRON_TTS_SPEED",
        "pitch": "ULTRON_TTS_PITCH",
        "metallic": "ULTRON_TTS_METALLIC",
        "modulation_depth": "ULTRON_TTS_MODULATION_DEPTH",
        "modulation_rate": "ULTRON_TTS_MODULATION_RATE",
        "saturation": "ULTRON_TTS_SATURATION",
        "brightness": "ULTRON_TTS_BRIGHTNESS",
        "output_level": "ULTRON_TTS_OUTPUT_LEVEL",
    }
    with settings_lock:
        for name, env_name in env_names.items():
            value = str(settings[name])
            set_key(str(ROOT / ".env"), env_name, value, quote_mode="always")
            os.environ[env_name] = value
        if assistant is not None:
            assistant.configure_voice(settings)
    return {"saved": True, "settings": settings}


@app.put("/api/settings/api-key")
async def save_api_key(payload: ApiKeyPayload, request: Request) -> dict[str, Any]:
    require_local_same_origin(request)
    api_key = payload.api_key.strip()
    if not api_key:
        raise HTTPException(status_code=422, detail="API key cannot be empty.")
    with settings_lock:
        set_key(str(ROOT / ".env"), "GEMINI_API_KEY", api_key, quote_mode="always")
        os.environ["GEMINI_API_KEY"] = api_key
        if assistant is not None:
            assistant.set_api_key(api_key)
    return {"saved": True, "api_key_configured": True}


async def send_response(text: str, epoch: int | None = None) -> None:
    response_epoch = session_epoch if epoch is None else epoch
    await broadcast({"type": "conversation", "role": "user", "text": text, "timestamp": timestamp()})
    await set_state("thinking")
    try:
        engine = await asyncio.to_thread(get_assistant)
        if response_epoch != session_epoch:
            return
        answer = await asyncio.to_thread(engine.generate_gemini_response, text)
        if response_epoch != session_epoch:
            return
        await broadcast({"type": "conversation", "role": "ultron", "text": answer, "timestamp": timestamp()})
        await set_state("speaking")
        await asyncio.to_thread(
            engine.speak,
            answer,
            level_callback=audio_level_publisher(asyncio.get_running_loop()),
            cancel_check=lambda: response_epoch != session_epoch,
        )
    except Exception as exc:
        if response_epoch != session_epoch:
            return
        log.exception("Assistant response failed")
        await broadcast({"type": "error", "message": str(exc)})
        await set_state("error")
    finally:
        if response_epoch == session_epoch and state != "error":
            await set_state("idle")


async def voice_session() -> None:
    capture_epoch = session_epoch
    try:
        engine = await asyncio.to_thread(get_assistant)
        await set_state("listening")
        audio = await asyncio.to_thread(engine.record_voice, 60, audio_level_publisher(asyncio.get_running_loop()))
        if capture_epoch != session_epoch:
            return
        if audio is None:
            await set_state("idle")
            return
        await set_state("processing")
        recognized = await asyncio.to_thread(engine.recognize_speech, audio)
        if capture_epoch != session_epoch:
            return
        if recognized:
            await send_response(recognized, capture_epoch)
        else:
            await broadcast({"type": "error", "message": "Speech was not recognized. Please try again."})
            await set_state("idle")
    except asyncio.CancelledError:
        return
    except Exception as exc:
        if capture_epoch != session_epoch:
            return
        log.exception("Voice interaction failed")
        await broadcast({"type": "error", "message": str(exc)})
        await set_state("error")


async def terminate_chat() -> None:
    global session_epoch, voice_task
    session_epoch += 1
    if assistant is not None:
        assistant.stop_listening()
        assistant.stop_speaking()
    if voice_task is not None and not voice_task.done():
        voice_task.cancel()
    if assistant is not None:
        await asyncio.to_thread(assistant.reset_conversation)
    await broadcast({"type": "conversation_clear"})
    await broadcast({"type": "session_terminated", "timestamp": timestamp()})
    voice_task = asyncio.create_task(voice_session())


async def terminate_ultron() -> None:
    global session_epoch, voice_task
    session_epoch += 1
    if assistant is not None:
        assistant.stop_listening()
        assistant.stop_speaking()
    if voice_task is not None and not voice_task.done():
        voice_task.cancel()
    await set_state("shutting_down")
    await broadcast({"type": "shutdown", "timestamp": timestamp()})
    server = getattr(app.state, "uvicorn_server", None)
    if server is not None:
        server.should_exit = True
    else:
        timer = threading.Timer(0.35, lambda: os.kill(os.getpid(), signal.SIGINT))
        timer.daemon = True
        timer.start()


async def stats_loop() -> None:
    while True:
        await broadcast({"type": "system_stats", "data": await asyncio.to_thread(system_stats)})
        await asyncio.sleep(1)


@app.on_event("startup")
async def startup() -> None:
    global state
    psutil.cpu_percent(interval=None)
    state = "idle"
    app.state.stats_task = asyncio.create_task(stats_loop())
    await broadcast({"type": "system_status", "status": "online"})


@app.on_event("shutdown")
async def shutdown() -> None:
    app.state.stats_task.cancel()
    if assistant is not None:
        assistant.stop_listening()
        assistant.stop_speaking()


@app.websocket("/ws")
async def websocket_endpoint(socket: WebSocket) -> None:
    global voice_task
    await socket.accept()
    async with clients_lock:
        clients.add(socket)
    await socket.send_json({"type": "voice_state", "state": state})
    await socket.send_json({"type": "system_stats", "data": await asyncio.to_thread(system_stats)})
    try:
        while True:
            message = await socket.receive_json()
            event = message.get("type")
            if event == "chat":
                text = str(message.get("text", "")).strip()
                if text:
                    asyncio.create_task(send_response(text))
            elif event == "listen":
                if voice_task is None or voice_task.done():
                    voice_task = asyncio.create_task(voice_session())
                else:
                    await socket.send_json({"type": "error", "message": "Voice capture is already active."})
            elif event == "stop_listening":
                if assistant is not None:
                    assistant.stop_listening()
                await set_state("idle")
            elif event == "terminate_chat":
                await terminate_chat()
            elif event == "terminate_ultron":
                await terminate_ultron()
    except WebSocketDisconnect:
        pass
    finally:
        async with clients_lock:
            clients.discard(socket)

