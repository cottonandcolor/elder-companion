import time
from google.adk.tools.tool_context import ToolContext


def save_memory(
    category: str,
    content: str,
    tool_context: ToolContext,
) -> dict:
    """Save something the user shared for future conversations.

    Call this when the user shares something personal or meaningful
    that would be nice to bring up in a future conversation.

    Args:
        category: Category of memory: 'family', 'hobby', 'health',
            'preference', 'story', 'upcoming_event', 'daily_life'.
        content: What to remember (brief summary).

    Returns:
        A dict confirming the memory was saved.
    """
    memory = {
        "category": category,
        "content": content,
        "timestamp": time.time(),
    }

    memories = tool_context.state.get("memories", [])
    memories.append(memory)
    tool_context.state["memories"] = memories

    return {"status": "success", "memory": memory}


def recall_memory(
    category: str,
    tool_context: ToolContext,
) -> dict:
    """Retrieve saved memories to bring up in conversation.

    Use this at the start of conversations or when looking for
    topics to discuss. Returns the most recent memories in the
    requested category.

    Args:
        category: Category to recall: 'family', 'hobby', 'health',
            'preference', 'story', 'upcoming_event', 'daily_life',
            or 'all' for everything.

    Returns:
        A dict containing matching memories, most recent first.
    """
    memories = tool_context.state.get("memories", [])

    if category == "all":
        matching = memories
    else:
        matching = [m for m in memories if m.get("category") == category]

    # Return most recent first, up to 10
    matching = sorted(matching, key=lambda m: m.get("timestamp", 0), reverse=True)[:10]

    return {
        "status": "success",
        "count": len(matching),
        "memories": matching,
    }
