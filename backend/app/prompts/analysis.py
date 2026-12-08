"""Prompt that asks the coach model for schema-valid JSON."""

from app.llm.base import LLMMessage
from app.schemas.message import MessageRead

ANALYSIS_INSTRUCTIONS = """\
You are a debate coach reviewing only the user's arguments, not the opponent's skill.
Be specific. Quote short excerpts from the user. Do not flatter.

Return a single JSON object and no markdown fences, with exactly these keys:
{
  "strongest_points": ["short sentence", "..."],
  "weakest_points": ["short sentence", "..."],
  "fallacies": [
    {"name": "fallacy name", "explanation": "why it applies", "excerpt": "user's words"}
  ],
  "suggested_improvements": ["concrete next step", "..."],
  "style_observations": ["how the user argues", "..."],
  "session_summary": "two or three sentences a future opponent can use as memory"
}

Rules:
- strongest_points, weakest_points, suggested_improvements, and style_observations \
each need 1 to 4 items.
- fallacies may be an empty list when none are present. Use a standard name \
such as "Hasty generalization", "Ad hominem", or "Bandwagon".
- session_summary must stand alone: include the topic and what the user struggled with.
- Base every claim on the transcript. Do not invent quotations.
"""


def render_transcript(topic: str, user_stance: str, messages: list[MessageRead]) -> str:
    lines = [f"Topic: {topic}", f"User stance: {user_stance}", "Transcript:"]
    for message in messages:
        speaker = "User" if message.role == "user" else "Opponent"
        lines.append(f"{speaker}: {message.content}")
    return "\n".join(lines)


def build_analysis_messages(
    *,
    topic: str,
    user_stance: str,
    messages: list[MessageRead],
) -> list[LLMMessage]:
    return [
        LLMMessage(role="system", content=ANALYSIS_INSTRUCTIONS.strip()),
        LLMMessage(
            role="user",
            content=render_transcript(topic, user_stance, messages),
        ),
    ]
