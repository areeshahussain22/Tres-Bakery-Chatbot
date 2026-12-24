# main.py — Tres Bakery Chatbot with Voice Support

import json
import base64
import rag
import time
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel

import conversation_manager as cm
import llm
import asr
import tts

app = FastAPI(title="Tres Bakery Chatbot")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─────────────────────────────────────────────────────────
# Pydantic models
# ─────────────────────────────────────────────────────────

class SessionRequest(BaseModel):
    session_id: str

class ChatRequest(BaseModel):
    session_id: str
    message: str

class TTSRequest(BaseModel):
    text: str
    session_id: str = ""


# tts.py — placeholder until we build the real one
def synthesize(text):
    return {"error": "TTS not implemented yet", "audio_bytes": None}

def check_health():
    return False

# ─────────────────────────────────────────────────────────
# Health check
# ─────────────────────────────────────────────────────────

@app.get("/health")
def health():
    tts_status = tts.check_health()
    return {
        "status": "ok",
        "ollama": llm.check_health(),
        "asr": asr.check_health(),
        "tts": tts_status,
        "active_sessions": cm.active_session_count()
    }


# ─────────────────────────────────────────────────────────
# Session management
# ─────────────────────────────────────────────────────────

@app.post("/session/new")
def new_session():
    session_id = cm.create_session()
    return {"session_id": session_id}

@app.post("/session/reset")
def reset_session(body: SessionRequest):
    cm.reset_session(body.session_id)
    return {"session_id": body.session_id, "message": "Session reset."}

@app.post("/session/end")
def end_session(body: SessionRequest):
    cm.end_session(body.session_id)
    return {"session_id": body.session_id, "message": "Session ended."}

@app.get("/session/info/{session_id}")
def session_info(session_id: str):
    info = cm.get_session_info(session_id)
    if not info:
        return {"error": "Session not found"}
    return info


# ─────────────────────────────────────────────────────────
# Text chat (non-streaming REST)
# ─────────────────────────────────────────────────────────

@app.post("/chat")
async def chat(body: ChatRequest):
    if not cm.get_session(body.session_id):
        body.session_id = cm.create_session()

    policy = cm.check_policy(body.message)
    cm.add_user_message(body.session_id, body.message)

    full_response, total_latency = await cm.run_chat_pipeline(
        body.session_id,
        body.message,
        warning=policy["warning"]
    )

    cm.add_assistant_message(body.session_id, full_response, total_latency)

    if policy["is_end"]:
        cm.end_session(body.session_id)

    return {
        "session_id":          body.session_id,
        "response":            full_response,
        "latency":             total_latency,
        "conversation_ended":  policy["is_end"]
    }


# ─────────────────────────────────────────────────────────
# ASR endpoint — audio bytes → transcribed text
# ─────────────────────────────────────────────────────────

@app.post("/voice/transcribe")
async def transcribe(
    audio: UploadFile = File(...),
    session_id: str = Form(default="")
):
    """
    Receive audio file (WebM/WAV from browser MediaRecorder),
    return transcribed text.
    """
    audio_bytes = await audio.read()
    mime_type = audio.content_type or "audio/webm"

    result = asr.transcribe_audio(audio_bytes, mime_type)

    if "error" in result and not result.get("text"):
        return {"error": result["error"], "text": ""}

    return {
        "text": result.get("text", ""),
        "language": result.get("language", "en"),
        "asr_latency": result.get("latency", 0),
        "session_id": session_id
    }


# ─────────────────────────────────────────────────────────
# TTS endpoint — text → audio bytes (WAV)
# ─────────────────────────────────────────────────────────

@app.post("/voice/synthesize")
def synthesize(body: TTSRequest):
    """
    Convert text to speech. Returns WAV audio as base64.
    """
    result = tts.synthesize(body.text)

    if "error" in result and not result.get("audio_bytes"):
        return {"error": result["error"]}

    audio_b64 = base64.b64encode(result["audio_bytes"]).decode("utf-8")

    return {
        "audio_base64": audio_b64,
        "sample_rate": result.get("sample_rate", 24000),
        "engine": result.get("engine", "unknown"),
        "tts_latency": result.get("latency", 0)
    }


@app.post("/voice/synthesize/raw")
def synthesize_raw(body: TTSRequest):
    """
    Convert text to speech. Returns raw WAV bytes (Content-Type: audio/wav).
    """
    result = tts.synthesize(body.text)

    if "error" in result or not result.get("audio_bytes"):
        return Response(content=b"", media_type="audio/wav", status_code=500)

    return Response(
        content=result["audio_bytes"],
        media_type="audio/wav",
        headers={"X-TTS-Latency": str(result.get("latency", 0)),
                 "X-TTS-Engine": result.get("engine", "unknown")}
    )


# ─────────────────────────────────────────────────────────
# Voice-chat endpoint — audio in, audio + text out
# Single round-trip: ASR → LLM → TTS
# ─────────────────────────────────────────────────────────

@app.post("/voice/chat")
async def voice_chat(
    audio: UploadFile = File(...),
    session_id: str = Form(default="")
):
    """
    Full voice pipeline:
      1. ASR: audio → text
      2. LLM: text → response text
      3. TTS: response text → audio
    Returns JSON with text transcript + base64 audio.
    """
    t_start = time.time()

    # Step 1: ASR
    audio_bytes = await audio.read()
    mime_type = audio.content_type or "audio/webm"
    asr_result = asr.transcribe_audio(audio_bytes, mime_type)

    user_text = asr_result.get("text", "").strip()
    if not user_text:
        return {"error": "Could not transcribe audio", "user_text": ""}

    # Step 2: Ensure session
    if not cm.get_session(session_id):
        session_id = cm.create_session()

    policy = cm.check_policy(user_text)
    cm.add_user_message(session_id, user_text)
    messages = cm.get_llm_messages(session_id, warning=policy["warning"])

    # Step 3: LLM inference
    full_response = ""
    llm_latency = 0
    for token in llm.stream_chat(messages):
        if token.startswith("__DONE__:"):
            llm_latency = float(token.split(":")[1])
        else:
            full_response += token

    cm.add_assistant_message(session_id, full_response, llm_latency)
    if policy["is_end"]:
        cm.end_session(session_id)

    # Step 4: TTS
    tts_result = tts.synthesize(full_response)
    audio_b64 = ""
    if tts_result.get("audio_bytes"):
        audio_b64 = base64.b64encode(tts_result["audio_bytes"]).decode("utf-8")

    total_latency = round(time.time() - t_start, 3)

    return {
        "session_id": session_id,
        "user_text": user_text,
        "response_text": full_response,
        "audio_base64": audio_b64,
        "sample_rate": tts_result.get("sample_rate", 24000),
        "asr_latency": asr_result.get("latency", 0),
        "llm_latency": llm_latency,
        "tts_latency": tts_result.get("latency", 0),
        "total_latency": total_latency,
        "conversation_ended": policy["is_end"]
    }


# ─────────────────────────────────────────────────────────
# WebSocket — streaming text chat (unchanged from original)
# ─────────────────────────────────────────────────────────

@app.websocket("/ws/chat")
async def websocket_chat(websocket: WebSocket):
    await websocket.accept()

    try:
        while True:
            raw = await websocket.receive_text()

            try:
                data         = json.loads(raw)
                session_id   = data.get("session_id", "")
                user_message = data.get("message", "").strip()
            except json.JSONDecodeError:
                await websocket.send_text(json.dumps({"error": "Invalid JSON"}))
                continue

            if not user_message:
                await websocket.send_text(json.dumps({"error": "Empty message"}))
                continue

            if not cm.get_session(session_id):
                session_id = cm.create_session()
                await websocket.send_text(json.dumps({
                    "session_id": session_id,
                    "event":      "session_created"
                }))

            policy = cm.check_policy(user_message)
            cm.add_user_message(session_id, user_message)

            # Build prompt with RAG + tools
            messages = await cm.get_llm_messages_full(
                session_id, user_message, warning=policy["warning"]
            )

            first_response = ""
            total_latency = 0
            ttft = 0

            # First LLM pass — stream tokens to client
            for token in llm.stream_chat(messages):
                if token.startswith("__DONE__:"):
                    parts         = token.split(":")
                    total_latency = float(parts[1])
                    ttft          = float(parts[2])
                else:
                    first_response  += token

            # Check for tool call
            from tool_orchestrator import handle_tool_call, strip_tool_call
            tool_name, tool_result = await handle_tool_call(first_response)

            if tool_name:
                clean     = strip_tool_call(first_response)
                follow_up = (
                    f"[TOOL RESULT from {tool_name}]: {tool_result}\n"
                    "Now respond naturally in English. Do NOT show any tool_call JSON."
                )
                messages.append({"role": "assistant", "content": clean})
                messages.append({"role": "user",      "content": follow_up})

                # Second LLM pass — stream final answer
                full_response = ""
                for token in llm.stream_chat(messages):
                    if token.startswith("__DONE__:"):
                        total_latency += float(token.split(":")[1])
                    else:
                        full_response += token
                        await websocket.send_text(json.dumps({"token": token}))

            else:
                # No tool call — stream the first response to frontend now
                full_response = first_response
                await websocket.send_text(json.dumps({"token": first_response}))

            cm.add_assistant_message(session_id, full_response, total_latency)

            if policy["is_end"]:
                cm.end_session(session_id)

            await websocket.send_text(json.dumps({
                "done":                 True,
                "latency":              total_latency,
                "ttft":                 ttft,
                "conversation_ended":   policy["is_end"]
            }))

    except WebSocketDisconnect:
        pass
    except Exception as e:
        try:
            await websocket.send_text(json.dumps({"error": str(e)}))
        except Exception:
            pass

# ─── Pre-load RAG at startup so first request doesn't timeout ───
@app.on_event("startup")
async def startup_preload():
    import asyncio
    print("[STARTUP] Pre-loading RAG embedding model...")
    try:
        await asyncio.get_event_loop().run_in_executor(None, rag.is_ready)
        print("[STARTUP] RAG ready.")
    except Exception as e:
        print(f"[STARTUP] RAG preload failed: {e}")