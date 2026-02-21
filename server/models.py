"""Pydantic models for Elder Companion WebSocket message protocol."""

from __future__ import annotations

from typing import Any, Optional

from pydantic import BaseModel


# --- Client -> Server Messages ---

class ClientConfig(BaseModel):
    type: str = "config"
    user_name: str = "Friend"
    medications: list[str] = []
    caregiver_name: str = ""
    caregiver_contact: str = ""


class ClientEndSession(BaseModel):
    type: str = "end_session"


class ClientTextCommand(BaseModel):
    type: str = "text_command"
    text: str


# --- Server -> Client Messages ---

class ServerConnectionReady(BaseModel):
    type: str = "connection_ready"
    session_id: str


class ServerAudioWhisper(BaseModel):
    type: str = "audio_response"
    data: str  # base64-encoded PCM
    mime_type: str = "audio/pcm;rate=24000"


class ServerWellnessUpdate(BaseModel):
    type: str = "wellness_update"
    current_mood: str = ""
    wellness_score: int = 0
    concerns_count: int = 0
    medications_taken: int = 0
    session_minutes: float = 0


class ServerEmergencyAlert(BaseModel):
    type: str = "emergency_alert"
    emergency_type: str
    description: str


class ServerCaregiverAlert(BaseModel):
    type: str = "caregiver_alert"
    alert_type: str
    message: str
    urgency: str


class ServerDailySummary(BaseModel):
    type: str = "daily_summary"
    summary: dict[str, Any]


class ServerErrorMessage(BaseModel):
    type: str = "error"
    message: str
