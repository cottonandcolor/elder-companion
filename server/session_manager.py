"""Companion session lifecycle management."""

from __future__ import annotations

import time
import uuid
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class CompanionSession:
    """Tracks a single companion conversation session."""

    session_id: str
    user_id: str
    user_name: str = "Friend"
    start_time: float = field(default_factory=time.time)
    medications: list[str] = field(default_factory=list)
    caregiver_name: str = ""
    caregiver_contact: str = ""
    is_active: bool = True


class SessionManager:
    """Manages active companion sessions."""

    def __init__(self) -> None:
        self._sessions: dict[str, CompanionSession] = {}

    def create_session(
        self,
        session_id: Optional[str] = None,
        user_name: str = "Friend",
        medications: Optional[list[str]] = None,
        caregiver_name: str = "",
        caregiver_contact: str = "",
    ) -> CompanionSession:
        if session_id is None:
            session_id = "session_" + uuid.uuid4().hex[:10]

        user_id = f"user_{uuid.uuid4().hex[:8]}"

        session = CompanionSession(
            session_id=session_id,
            user_id=user_id,
            user_name=user_name,
            medications=medications or [],
            caregiver_name=caregiver_name,
            caregiver_contact=caregiver_contact,
        )
        self._sessions[session_id] = session
        return session

    def get_session(self, session_id: str) -> Optional[CompanionSession]:
        return self._sessions.get(session_id)

    def end_session(self, session_id: str) -> Optional[CompanionSession]:
        session = self._sessions.get(session_id)
        if session:
            session.is_active = False
        return session

    def remove_session(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)

    @property
    def active_count(self) -> int:
        return sum(1 for s in self._sessions.values() if s.is_active)
