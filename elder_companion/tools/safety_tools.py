import time
from google.adk.tools.tool_context import ToolContext


def detect_emergency(
    emergency_type: str,
    description: str,
    tool_context: ToolContext,
) -> dict:
    """Flag an emergency situation detected in the conversation.

    Call this IMMEDIATELY when the user mentions falls, severe pain,
    breathing difficulties, or other medical emergencies.

    Args:
        emergency_type: Type of emergency: 'fall', 'pain', 'breathing',
            'confusion', 'bleeding', 'other'.
        description: What the user said or described.

    Returns:
        A dict confirming the emergency was flagged.
    """
    emergency = {
        "type": emergency_type,
        "description": description,
        "timestamp": time.time(),
        "resolved": False,
    }

    emergencies = tool_context.state.get("emergencies", [])
    emergencies.append(emergency)
    tool_context.state["emergencies"] = emergencies
    tool_context.state["has_active_emergency"] = True

    # Also add to health concerns with high severity
    concerns = tool_context.state.get("health_concerns", [])
    concerns.append({
        "type": emergency_type,
        "detail": f"EMERGENCY: {description}",
        "severity": "critical",
        "timestamp": time.time(),
    })
    tool_context.state["health_concerns"] = concerns

    return {
        "status": "emergency_flagged",
        "emergency": emergency,
        "action": "Caregiver should be alerted. Advise user to call 911 if serious.",
    }


def alert_caregiver(
    alert_type: str,
    message: str,
    urgency: str,
    tool_context: ToolContext,
) -> dict:
    """Send an alert to the user's caregiver/family member.

    Args:
        alert_type: Type of alert: 'emergency', 'health_concern',
            'mood_concern', 'missed_medication', 'wellness_check'.
        message: The alert message to send.
        urgency: How urgent: 'low', 'medium', 'high', 'critical'.

    Returns:
        A dict confirming the alert was queued.
    """
    alert = {
        "type": alert_type,
        "message": message,
        "urgency": urgency,
        "timestamp": time.time(),
        "sent": False,
    }

    alerts = tool_context.state.get("caregiver_alerts", [])
    alerts.append(alert)
    tool_context.state["caregiver_alerts"] = alerts
    tool_context.state["pending_alert"] = alert

    return {"status": "success", "alert": alert}


def generate_daily_summary(tool_context: ToolContext) -> dict:
    """Generate the daily wellness summary for the caregiver.

    Compiles all tracked data from this session into a structured
    report. Call this when the conversation ends.

    Returns:
        A dict containing the complete daily wellness summary.
    """
    now = time.time()
    start_time = tool_context.state.get("session_start_time", now)
    user_name = tool_context.state.get("user_name", "Your loved one")

    mood_history = tool_context.state.get("mood_history", [])
    concerns = tool_context.state.get("health_concerns", [])
    medications = tool_context.state.get("medications_taken", [])
    activities = tool_context.state.get("activities_done", [])
    memories = tool_context.state.get("memories", [])
    emergencies = tool_context.state.get("emergencies", [])
    social = tool_context.state.get("social_suggestions", [])
    topics = tool_context.state.get("topics_discussed", [])

    # Dominant mood
    if mood_history:
        moods = [m["mood"] for m in mood_history]
        dominant_mood = max(set(moods), key=moods.count)
    else:
        dominant_mood = "not assessed"

    # Wellness score
    score = 8
    if dominant_mood in ("sad", "lonely"):
        score -= 2
    elif dominant_mood in ("confused", "agitated"):
        score -= 3
    critical_count = sum(1 for c in concerns if c.get("severity") in ("high", "critical"))
    score -= critical_count * 2
    score = max(1, min(10, score))

    # Medications
    meds_taken = [m["medication"] for m in medications if m.get("taken")]
    meds_missed = [m["medication"] for m in medications if not m.get("taken")]

    summary = {
        "user_name": user_name,
        "date": time.strftime("%Y-%m-%d"),
        "session_duration_minutes": round((now - start_time) / 60, 1),
        "wellness_score": score,
        "mood": {
            "dominant": dominant_mood,
            "history": [
                {"mood": m["mood"], "notes": m.get("notes", "")}
                for m in mood_history
            ],
        },
        "health_concerns": [
            {"type": c["type"], "detail": c["detail"], "severity": c["severity"]}
            for c in concerns
        ],
        "emergencies": [
            {"type": e["type"], "description": e["description"]}
            for e in emergencies
        ],
        "medications": {
            "taken": meds_taken,
            "missed": meds_missed,
        },
        "activities": [
            {"type": a["type"], "suggestion": a["suggestion"]}
            for a in activities
        ],
        "topics_discussed": topics,
        "memories_shared": len(memories),
        "social_engagement": len(social),
    }

    tool_context.state["daily_summary"] = summary
    return {"status": "success", "summary": summary}
