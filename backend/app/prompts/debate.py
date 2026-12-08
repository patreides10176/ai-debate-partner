"""Assemble the opponent prompt for a single turn."""

from app.llm.base import LLMMessage
from app.prompts.persona import OPPONENT_PERSONA, OPPONENT_RULES
from app.schemas.citation import Source
from app.schemas.message import MessageRead


def render_sources(sources: list[Source]) -> str:
    if not sources:
        return (
            "No sources were retrieved. Make the argument without citations "
            "and return an empty cited_source_ids list."
        )
    lines = ["Available sources. Cite these ids only:"]
    for source in sources:
        mock_note = " [MOCK SOURCE]" if source.is_mock else ""
        lines.append(
            f"[{source.id}] {source.title}{mock_note} | {source.publisher} | {source.locator}"
        )
        lines.append(f"    {source.snippet}")
    return "\n".join(lines)


def build_debate_messages(
    *,
    topic: str,
    user_stance: str,
    opponent_stance: str,
    memory_block: str,
    sources: list[Source],
    history: list[MessageRead],
    user_turn: str,
) -> list[LLMMessage]:
    """Return the full message list for one opponent reply.

    History excludes the new user turn, which is appended last so the model
    answers the latest argument.
    """
    system = "\n\n".join(
        [
            OPPONENT_PERSONA.strip(),
            OPPONENT_RULES.strip(),
            (
                f"Topic: {topic}\n"
                f"User's stance: {user_stance}\n"
                f"Your stance: {opponent_stance}"
            ),
            memory_block.strip(),
            render_sources(sources),
            (
                "Respond with a single JSON object and no markdown fences:\n"
                '{"reply": "your argument", "cited_source_ids": ["id"]}\n'
                "The reply is what the user reads. cited_source_ids must be a "
                "subset of the ids above."
            ),
        ]
    )
    messages = [LLMMessage(role="system", content=system)]
    for turn in history:
        role = "assistant" if turn.role == "assistant" else "user"
        messages.append(LLMMessage(role=role, content=turn.content))
    messages.append(LLMMessage(role="user", content=user_turn.strip()))
    return messages
