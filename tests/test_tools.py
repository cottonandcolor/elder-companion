"""Unit tests for Elder Companion tools."""

import time
from unittest.mock import MagicMock

from elder_companion.tools.wellness_tools import log_mood, log_health_concern, assess_wellness
from elder_companion.tools.reminder_tools import check_medication, suggest_activity, suggest_social_contact
from elder_companion.tools.memory_tools import save_memory, recall_memory
from elder_companion.tools.safety_tools import detect_emergency, alert_caregiver, generate_daily_summary


def _ctx(state=None):
    ctx = MagicMock()
    ctx.state = state or {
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
        "session_start_time": time.time(),
        "user_name": "Margaret",
        "current_mood": "unknown",
        "has_active_emergency": False,
    }
    return ctx


class TestLogMood:
    def test_logs_happy_mood(self):
        ctx = _ctx()
        result = log_mood("happy", "high", "Laughing about garden stories", ctx)
        assert result["status"] == "success"
        assert result["mood"] == "happy"
        assert result["flagged"] is False
        assert len(ctx.state["mood_history"]) == 1

    def test_flags_confused_mood(self):
        ctx = _ctx()
        result = log_mood("confused", "medium", "Repeated same question 3 times", ctx)
        assert result["flagged"] is True
        assert len(ctx.state["health_concerns"]) == 1
        assert ctx.state["health_concerns"][0]["severity"] == "high"

    def test_flags_sad_mood(self):
        ctx = _ctx()
        result = log_mood("sad", "high", "Mentioned missing spouse", ctx)
        assert result["flagged"] is True


class TestLogHealthConcern:
    def test_logs_concern(self):
        ctx = _ctx()
        result = log_health_concern("pain", "Mentioned back pain", "medium", ctx)
        assert result["status"] == "success"
        assert len(ctx.state["health_concerns"]) == 1

    def test_multiple_concerns(self):
        ctx = _ctx()
        log_health_concern("sleep", "Didn't sleep well", "low", ctx)
        log_health_concern("appetite", "Skipped breakfast", "low", ctx)
        assert len(ctx.state["health_concerns"]) == 2


class TestCheckMedication:
    def test_medication_taken(self):
        ctx = _ctx()
        result = check_medication("aspirin", True, ctx)
        assert result["taken"] is True
        assert len(ctx.state["medications_taken"]) == 1
        assert len(ctx.state["health_concerns"]) == 0

    def test_medication_not_taken(self):
        ctx = _ctx()
        result = check_medication("metformin", False, ctx)
        assert result["taken"] is False
        assert len(ctx.state["health_concerns"]) == 1


class TestSuggestActivity:
    def test_accepted_activity(self):
        ctx = _ctx()
        result = suggest_activity("physical", "Take a short walk", True, ctx)
        assert result["status"] == "success"
        assert len(ctx.state["activities_done"]) == 1

    def test_declined_activity(self):
        ctx = _ctx()
        result = suggest_activity("social", "Call daughter", False, ctx)
        assert len(ctx.state["activities_done"]) == 0
        assert len(ctx.state["activities_suggested"]) == 1


class TestSaveAndRecallMemory:
    def test_save_memory(self):
        ctx = _ctx()
        result = save_memory("family", "Has a grandson named Tommy who plays soccer", ctx)
        assert result["status"] == "success"
        assert len(ctx.state["memories"]) == 1

    def test_recall_by_category(self):
        ctx = _ctx()
        ctx.state["memories"] = [
            {"category": "family", "content": "Grandson Tommy", "timestamp": time.time()},
            {"category": "hobby", "content": "Loves gardening", "timestamp": time.time()},
        ]
        result = recall_memory("family", ctx)
        assert result["count"] == 1
        assert result["memories"][0]["content"] == "Grandson Tommy"

    def test_recall_all(self):
        ctx = _ctx()
        ctx.state["memories"] = [
            {"category": "family", "content": "A", "timestamp": 1},
            {"category": "hobby", "content": "B", "timestamp": 2},
        ]
        result = recall_memory("all", ctx)
        assert result["count"] == 2


class TestDetectEmergency:
    def test_flags_emergency(self):
        ctx = _ctx()
        result = detect_emergency("fall", "Said 'I fell and can't get up'", ctx)
        assert result["status"] == "emergency_flagged"
        assert ctx.state["has_active_emergency"] is True
        assert len(ctx.state["emergencies"]) == 1
        # Also logs as health concern
        assert any(c["severity"] == "critical" for c in ctx.state["health_concerns"])


class TestAlertCaregiver:
    def test_sends_alert(self):
        ctx = _ctx()
        result = alert_caregiver("health_concern", "Confusion detected", "high", ctx)
        assert result["status"] == "success"
        assert len(ctx.state["caregiver_alerts"]) == 1
        assert ctx.state["pending_alert"]["urgency"] == "high"


class TestGenerateDailySummary:
    def test_full_summary(self):
        ctx = _ctx()
        ctx.state["session_start_time"] = time.time() - 900  # 15 min ago
        ctx.state["user_name"] = "Margaret"
        ctx.state["mood_history"] = [
            {"mood": "content", "confidence": "high", "notes": "Cheerful", "timestamp": time.time()},
        ]
        ctx.state["health_concerns"] = [
            {"type": "sleep", "detail": "Slept poorly", "severity": "low", "timestamp": time.time()},
        ]
        ctx.state["medications_taken"] = [
            {"medication": "aspirin", "taken": True, "timestamp": time.time()},
        ]
        ctx.state["memories"] = [{"category": "family", "content": "test", "timestamp": time.time()}]

        result = generate_daily_summary(ctx)

        assert result["status"] == "success"
        s = result["summary"]
        assert s["user_name"] == "Margaret"
        assert s["wellness_score"] >= 1
        assert s["mood"]["dominant"] == "content"
        assert len(s["medications"]["taken"]) == 1
        assert s["memories_shared"] == 1
