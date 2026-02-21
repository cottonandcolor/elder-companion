import time
from google.adk.tools.tool_context import ToolContext


def check_medication(
    medication_name: str,
    taken: bool,
    tool_context: ToolContext,
) -> dict:
    """Log whether a medication was taken.

    Args:
        medication_name: Name of the medication.
        taken: True if the user confirmed they took it, False otherwise.

    Returns:
        A dict confirming the medication status was logged.
    """
    entry = {
        "medication": medication_name,
        "taken": taken,
        "timestamp": time.time(),
    }

    medications = tool_context.state.get("medications_taken", [])
    medications.append(entry)
    tool_context.state["medications_taken"] = medications

    # If not taken, log as a mild concern
    if not taken:
        concerns = tool_context.state.get("health_concerns", [])
        concerns.append({
            "type": "medication",
            "detail": f"Did not take {medication_name}",
            "severity": "low",
            "timestamp": time.time(),
        })
        tool_context.state["health_concerns"] = concerns

    return {"status": "success", "medication": medication_name, "taken": taken}


def suggest_activity(
    activity_type: str,
    suggestion: str,
    accepted: bool,
    tool_context: ToolContext,
) -> dict:
    """Log an activity suggestion and whether the user was receptive.

    Args:
        activity_type: Category: 'physical', 'social', 'mental', 'creative'.
        suggestion: What was suggested.
        accepted: True if the user seemed interested, False if they declined.

    Returns:
        A dict confirming the suggestion was logged.
    """
    entry = {
        "type": activity_type,
        "suggestion": suggestion,
        "accepted": accepted,
        "timestamp": time.time(),
    }

    activities = tool_context.state.get("activities_suggested", [])
    activities.append(entry)
    tool_context.state["activities_suggested"] = activities

    if accepted:
        done = tool_context.state.get("activities_done", [])
        done.append(entry)
        tool_context.state["activities_done"] = done

    return {"status": "success", "activity": entry}


def suggest_social_contact(
    contact_name: str,
    relationship: str,
    reason: str,
    tool_context: ToolContext,
) -> dict:
    """Suggest the user reach out to a family member or friend.

    Args:
        contact_name: Name of the person to contact.
        relationship: Relationship (e.g., 'daughter', 'friend', 'neighbor').
        reason: Why this suggestion is being made.

    Returns:
        A dict confirming the suggestion was logged.
    """
    entry = {
        "contact": contact_name,
        "relationship": relationship,
        "reason": reason,
        "timestamp": time.time(),
    }

    social = tool_context.state.get("social_suggestions", [])
    social.append(entry)
    tool_context.state["social_suggestions"] = social

    return {"status": "success", "suggestion": entry}
