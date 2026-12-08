"""Render stored profile and past sessions into a prompt block."""

from app.models import DebateSession, RhetoricalProfile

_EMPTY_MEMORY = (
    "No prior debates are on record. This is the user's first session. "
    "Do not invent weaknesses or a rhetorical history."
)


def _labels(items: list | None, *, limit: int = 5) -> list[str]:
    if not items:
        return []
    rendered: list[str] = []
    for item in items[:limit]:
        if isinstance(item, dict) and item.get("label"):
            count = item.get("count", 1)
            rendered.append(f"- {item['label']} (seen {count})")
    return rendered


def render_memory_context(
    profile: RhetoricalProfile | None,
    past_sessions: list[DebateSession],
) -> str:
    """Build the memory block injected into a new debate prompt."""
    if profile is None and not past_sessions:
        return _EMPTY_MEMORY

    lines = ["What you already know about this debater:"]

    weaknesses = _labels(profile.weaknesses if profile else None)
    fallacies = _labels(profile.recurring_fallacies if profile else None)
    strengths = _labels(profile.strengths if profile else None)
    traits = _labels(profile.style_traits if profile else None)

    lines.append("Weak spots to press, without announcing that you are doing so:")
    lines.extend(weaknesses or ["- None recorded yet."])
    lines.append("Recurring fallacies:")
    lines.extend(fallacies or ["- None recorded yet."])
    lines.append("Strengths to respect:")
    lines.extend(strengths or ["- None recorded yet."])
    lines.append("Rhetorical style:")
    lines.extend(traits or ["- None recorded yet."])

    lines.append("Recent sessions:")
    if not past_sessions:
        lines.append("- None yet.")
    else:
        for session in past_sessions:
            summary = (session.summary or "No summary recorded.").strip()
            lines.append(f"- {session.topic}: {summary}")

    return "\n".join(lines)
