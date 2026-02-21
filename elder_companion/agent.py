from google.adk.agents import Agent
from google.genai import types

from elder_companion.prompts.companion_instructions import COMPANION_SYSTEM_INSTRUCTION
from elder_companion.tools.wellness_tools import (
    log_mood,
    log_health_concern,
    assess_wellness,
)
from elder_companion.tools.reminder_tools import (
    check_medication,
    suggest_activity,
    suggest_social_contact,
)
from elder_companion.tools.memory_tools import (
    save_memory,
    recall_memory,
)
from elder_companion.tools.safety_tools import (
    detect_emergency,
    alert_caregiver,
    generate_daily_summary,
)

root_agent = Agent(
    model="gemini-live-2.5-flash-native-audio",
    name="elder_companion",
    description=(
        "Sunny — a warm, caring AI companion for elderly individuals "
        "living alone. Provides daily conversation, wellness monitoring, "
        "medication reminders, and caregiver alerts."
    ),
    instruction=COMPANION_SYSTEM_INSTRUCTION,
    tools=[
        log_mood,
        log_health_concern,
        assess_wellness,
        check_medication,
        suggest_activity,
        suggest_social_contact,
        save_memory,
        recall_memory,
        detect_emergency,
        alert_caregiver,
        generate_daily_summary,
    ],
    generate_content_config=types.GenerateContentConfig(
        temperature=0.8,
        response_modalities=["AUDIO"],
    ),
)
