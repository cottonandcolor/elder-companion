import time
from google.adk.tools.tool_context import ToolContext


def log_mood(
    mood: str,
    confidence: str,
    notes: str,
    tool_context: ToolContext,
) -> dict:
    """Log the user's detected mood during conversation.

    Args:
        mood: Detected mood. One of: 'happy', 'content', 'neutral',
            'lonely', 'sad', 'confused', 'agitated'.
        confidence: How confident the assessment is: 'low', 'medium', 'high'.
        notes: Brief notes on what indicated this mood.

    Returns:
        A dict confirming the mood was logged.
    """
    entry = {
        "mood": mood,
        "confidence": confidence,
        "notes": notes,
        "timestamp": time.time(),
    }

    mood_history = tool_context.state.get("mood_history", [])
    mood_history.append(entry)
    tool_context.state["mood_history"] = mood_history
    tool_context.state["current_mood"] = mood

    # Flag concerning moods for caregiver summary
    concerning = mood in ("sad", "confused", "agitated")
    if concerning:
        concerns = tool_context.state.get("health_concerns", [])
        concerns.append({
            "type": "mood",
            "detail": f"Mood detected as {mood}: {notes}",
            "severity": "medium" if mood != "confused" else "high",
            "timestamp": time.time(),
        })
        tool_context.state["health_concerns"] = concerns

    return {"status": "success", "mood": mood, "flagged": concerning}


def log_health_concern(
    concern_type: str,
    description: str,
    severity: str,
    tool_context: ToolContext,
) -> dict:
    """Log a health concern observed during conversation.

    Args:
        concern_type: Category: 'pain', 'confusion', 'sleep', 'appetite',
            'mobility', 'medication', 'other'.
        description: Brief description of the concern.
        severity: How serious: 'low', 'medium', 'high'.

    Returns:
        A dict confirming the concern was logged.
    """
    concern = {
        "type": concern_type,
        "detail": description,
        "severity": severity,
        "timestamp": time.time(),
    }

    concerns = tool_context.state.get("health_concerns", [])
    concerns.append(concern)
    tool_context.state["health_concerns"] = concerns

    return {"status": "success", "concern": concern}


def assess_wellness(tool_context: ToolContext) -> dict:
    """Assess overall wellness based on tracked data from this session.

    Returns:
        A dict with wellness assessment including mood trend,
        health concerns count, and activity level.
    """
    mood_history = tool_context.state.get("mood_history", [])
    concerns = tool_context.state.get("health_concerns", [])
    medications_taken = tool_context.state.get("medications_taken", [])
    activities_done = tool_context.state.get("activities_done", [])

    # Determine dominant mood
    if mood_history:
        moods = [m["mood"] for m in mood_history]
        dominant_mood = max(set(moods), key=moods.count)
    else:
        dominant_mood = "unknown"

    # Count high-severity concerns
    high_concerns = sum(1 for c in concerns if c.get("severity") == "high")

    # Overall wellness score (simple heuristic)
    score = 8  # Start at 8/10
    if dominant_mood in ("sad", "lonely"):
        score -= 2
    elif dominant_mood == "confused":
        score -= 3
    elif dominant_mood == "agitated":
        score -= 2
    score -= high_concerns * 2
    score = max(1, min(10, score))

    assessment = {
        "wellness_score": score,
        "dominant_mood": dominant_mood,
        "health_concerns_count": len(concerns),
        "high_severity_concerns": high_concerns,
        "medications_taken_count": len(medications_taken),
        "activities_count": len(activities_done),
    }

    tool_context.state["wellness_assessment"] = assessment
    return {"status": "success", "assessment": assessment}
