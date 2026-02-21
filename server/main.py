"""FastAPI backend for Elder Companion.

Bridges the browser client (WebSocket) to the ADK companion agent
via Gemini Live API.
"""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import os
import time

from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from google.adk.agents import LiveRequestQueue
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

from elder_companion.agent import root_agent
from server.session_manager import SessionManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Elder Companion", version="1.0.0")

FRONTEND_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "frontend")
app.mount("/static", StaticFiles(directory=FRONTEND_DIR), name="static")

session_service = InMemorySessionService()
session_manager = SessionManager()

APP_NAME = "elder_companion"


@app.get("/")
async def root():
    return FileResponse(os.path.join(FRONTEND_DIR, "index.html"))


@app.get("/health")
async def health():
    return {"status": "healthy", "active_sessions": session_manager.active_count}


@app.websocket("/ws/companion/{session_id}")
async def companion_websocket(websocket: WebSocket, session_id: str):
    await websocket.accept()
    logger.info(f"Client connected: {session_id}")

    companion_session = session_manager.create_session(session_id=session_id)

    initial_state = {
        "session_start_time": time.time(),
        "user_name": "Friend",
        "medications": [],
        "mood_history": [],
        "health_concerns": [],
        "medications_taken": [],
        "activities_done": [],
        "activities_suggested": [],
        "memories": [],
        "emergencies": [],
        "caregiver_alerts": [],
        "social_suggestions": [],
        "topics_discussed": [],
        "current_mood": "unknown",
        "has_active_emergency": False,
    }

    adk_session = await session_service.create_session(
        app_name=APP_NAME,
        user_id=companion_session.user_id,
        session_id=companion_session.session_id,
        state=initial_state,
    )

    runner = Runner(
        agent=root_agent,
        app_name=APP_NAME,
        session_service=session_service,
    )
    live_queue = LiveRequestQueue()

    is_running = True
    last_wellness_check = 0

    await websocket.send_json({
        "type": "connection_ready",
        "session_id": session_id,
    })

    async def receive_from_client():
        nonlocal is_running
        try:
            while is_running:
                data = await websocket.receive()

                if "bytes" in data:
                    pcm_data = data["bytes"]
                    if pcm_data:
                        live_request = types.LiveClientRealtimeInput(
                            media_chunks=[
                                types.Blob(
                                    data=pcm_data,
                                    mime_type="audio/pcm;rate=16000",
                                )
                            ]
                        )
                        await live_queue.send(live_request)

                elif "text" in data:
                    msg = json.loads(data["text"])
                    msg_type = msg.get("type", "")

                    if msg_type == "config":
                        current = await session_service.get_session(
                            app_name=APP_NAME,
                            user_id=companion_session.user_id,
                            session_id=companion_session.session_id,
                        )
                        if current:
                            current.state["user_name"] = msg.get("user_name", "Friend")
                            current.state["medications"] = msg.get("medications", [])
                        companion_session.user_name = msg.get("user_name", "Friend")
                        companion_session.medications = msg.get("medications", [])
                        companion_session.caregiver_name = msg.get("caregiver_name", "")
                        companion_session.caregiver_contact = msg.get("caregiver_contact", "")
                        logger.info(f"Config updated: {msg}")

                    elif msg_type == "end_session":
                        live_request = types.LiveClientContent(
                            turns=[
                                types.Content(
                                    role="user",
                                    parts=[
                                        types.Part.from_text(
                                            "Our conversation is ending now. "
                                            "Please call generate_daily_summary "
                                            "to create the wellness report, then "
                                            "say a warm goodbye."
                                        )
                                    ],
                                )
                            ]
                        )
                        await live_queue.send(live_request)

                    elif msg_type == "text_command":
                        text = msg.get("text", "")
                        if text:
                            live_request = types.LiveClientContent(
                                turns=[
                                    types.Content(
                                        role="user",
                                        parts=[types.Part.from_text(text)],
                                    )
                                ]
                            )
                            await live_queue.send(live_request)

        except WebSocketDisconnect:
            logger.info(f"Client disconnected: {session_id}")
            is_running = False
            live_queue.close()
        except Exception as e:
            logger.error(f"Error receiving: {e}")
            is_running = False
            live_queue.close()

    async def send_to_client():
        nonlocal is_running, last_wellness_check
        try:
            async for event in runner.run_live(
                session=adk_session,
                live_request_queue=live_queue,
            ):
                if not is_running:
                    break

                # Forward audio responses
                if hasattr(event, "content") and event.content:
                    for part in event.content.parts:
                        if hasattr(part, "inline_data") and part.inline_data:
                            audio_b64 = base64.b64encode(
                                part.inline_data.data
                            ).decode("utf-8")
                            await websocket.send_json({
                                "type": "audio_response",
                                "data": audio_b64,
                                "mime_type": (
                                    part.inline_data.mime_type
                                    or "audio/pcm;rate=24000"
                                ),
                            })

                # Check state for updates
                try:
                    current = await session_service.get_session(
                        app_name=APP_NAME,
                        user_id=companion_session.user_id,
                        session_id=companion_session.session_id,
                    )
                    if not current:
                        continue

                    # Emergency alerts
                    if current.state.get("has_active_emergency"):
                        emergencies = current.state.get("emergencies", [])
                        for e in emergencies:
                            if not e.get("resolved"):
                                await websocket.send_json({
                                    "type": "emergency_alert",
                                    "emergency_type": e["type"],
                                    "description": e["description"],
                                })
                                e["resolved"] = True
                        current.state["has_active_emergency"] = False

                    # Caregiver alerts
                    pending = current.state.get("pending_alert")
                    if pending:
                        await websocket.send_json({
                            "type": "caregiver_alert",
                            "alert_type": pending["type"],
                            "message": pending["message"],
                            "urgency": pending["urgency"],
                        })
                        current.state["pending_alert"] = None

                    # Periodic wellness updates (every 30 seconds)
                    now = time.time()
                    if now - last_wellness_check > 30:
                        elapsed = (now - current.state.get("session_start_time", now)) / 60
                        await websocket.send_json({
                            "type": "wellness_update",
                            "current_mood": current.state.get("current_mood", ""),
                            "concerns_count": len(current.state.get("health_concerns", [])),
                            "medications_taken": len([
                                m for m in current.state.get("medications_taken", [])
                                if m.get("taken")
                            ]),
                            "session_minutes": round(elapsed, 1),
                        })
                        last_wellness_check = now

                    # Daily summary
                    summary = current.state.get("daily_summary")
                    if summary:
                        await websocket.send_json({
                            "type": "daily_summary",
                            "summary": summary,
                        })
                        current.state["daily_summary"] = None

                except Exception as e:
                    logger.warning(f"State check error: {e}")

        except Exception as e:
            logger.error(f"Agent error: {e}")
            if is_running:
                try:
                    await websocket.send_json({
                        "type": "error",
                        "message": str(e),
                    })
                except Exception:
                    pass
        finally:
            is_running = False
            session_manager.end_session(session_id)

    try:
        await asyncio.gather(receive_from_client(), send_to_client())
    except Exception as e:
        logger.error(f"Session error: {e}")
    finally:
        session_manager.remove_session(session_id)
