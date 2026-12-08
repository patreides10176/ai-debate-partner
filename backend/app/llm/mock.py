"""Offline opponent and coach. Default provider; no network and no API key.

Citations are chosen from ids that appear in the prompt. The mock never
invents a real-looking URL.
"""

import re

from app.llm.base import LLMMessage, LLMResult
from app.llm.parsing import extract_json_object

_SOURCE_ID = re.compile(r"\[(src_[^\]]+)\]")
_TOPIC = re.compile(r"^Topic:\s*(.+)$", re.MULTILINE)
_STANCE = re.compile(r"^User's stance:\s*(.+)$", re.MULTILINE)


class MockProvider:
    """Deterministic stand-in that still follows the real JSON contracts."""

    name = "mock"

    def __init__(self, model: str = "mock-debate-1") -> None:
        self.model = model

    def complete(self, messages: list[LLMMessage], *, purpose: str) -> LLMResult:
        if purpose == "analysis":
            content = self._analysis(messages)
        elif purpose == "debate":
            content = self._debate(messages)
        else:
            raise ValueError(f"Unknown purpose: {purpose}")
        return LLMResult(content=content, provider=self.name, model=self.model)

    def _debate(self, messages: list[LLMMessage]) -> str:
        system = next((m.content for m in messages if m.role == "system"), "")
        user_turn = next((m.content for m in reversed(messages) if m.role == "user"), "")
        topic = _first(_TOPIC, system) or "the topic"
        stance = _first(_STANCE, system) or "the user's position"
        source_ids = _SOURCE_ID.findall(system)
        cited = source_ids[:2]
        excerpt = _excerpt(user_turn)
        reply = (
            f"Taking the other side on {topic}: the claim that {stance.rstrip('.')} "
            f"is weaker than it sounds. You wrote “{excerpt}” That move asserts the "
            f"conclusion without answering the cost, the alternative, or who bears "
            f"the risk. A fairer reading is that the burden sits with the change you "
            f"want, and the briefing in front of us points at the tradeoff rather "
            f"than the slogan. What concrete evidence would actually move you?"
        )
        payload = {"reply": reply, "cited_source_ids": cited}
        return _dump(payload)

    def _analysis(self, messages: list[LLMMessage]) -> str:
        transcript = next((m.content for m in reversed(messages) if m.role == "user"), "")
        user_lines = [
            line.split(":", 1)[1].strip()
            for line in transcript.splitlines()
            if line.startswith("User:")
        ]
        combined = " ".join(user_lines).strip()
        topic = _first(_TOPIC, transcript) or "the topic"
        excerpt = _excerpt(combined or topic)
        lowered = combined.lower()

        strengths = ["You stated a position the other side can actually answer."]
        if "because" in lowered:
            strengths.append("You gave a reason instead of only restating the conclusion.")

        weaknesses = []
        if len(combined) < 80:
            weaknesses.append("The argument is too short to carry evidence or a definition.")
        if not any(token in lowered for token in ("because", "evidence", "study", "data")):
            weaknesses.append("You asserted the claim without pointing at evidence.")
        if not weaknesses:
            weaknesses.append(
                "The argument names a cause but does not test the obvious alternative."
            )

        fallacies = []
        if any(token in lowered for token in ("always", "never", "every single")):
            fallacies.append(
                {
                    "name": "Hasty generalization",
                    "explanation": (
                        "A universal claim is doing work that a narrower claim should do."
                    ),
                    "excerpt": excerpt,
                }
            )
        if any(token in lowered for token in ("everyone knows", "nobody believes", "people agree")):
            fallacies.append(
                {
                    "name": "Bandwagon",
                    "explanation": "Popularity is treated as a reason the claim is true.",
                    "excerpt": excerpt,
                }
            )
        if any(token in lowered for token in ("idiot", "stupid", "moron")):
            fallacies.append(
                {
                    "name": "Ad hominem",
                    "explanation": "The attack lands on a person instead of the argument.",
                    "excerpt": excerpt,
                }
            )

        style = ["Direct and assertive."]
        if any(token in lowered for token in ("maybe", "might", "perhaps", "i think")):
            style = ["Exploratory, with hedges around the main claim."]

        gave_reason = "because" in lowered or any(
            token in lowered for token in ("evidence", "study", "data")
        )
        if gave_reason:
            summary_lead = (
                f"On {topic}, the user gave a reason but left the obvious alternative untested."
            )
        else:
            summary_lead = f"On {topic}, the user argued from assertion more than evidence."
        payload = {
            "strongest_points": strengths[:4],
            "weakest_points": weaknesses[:4],
            "fallacies": fallacies[:4],
            "suggested_improvements": [
                "Define the key term before you rely on it.",
                "Attach one specific fact, figure, or case to the main claim.",
            ],
            "style_observations": style,
            "session_summary": (
                f"{summary_lead} A future opponent should ask for a definition and one "
                f"concrete case. Sample line: “{excerpt}”"
            ),
        }
        return _dump(payload)


def _first(pattern: re.Pattern[str], text: str) -> str | None:
    match = pattern.search(text)
    if not match:
        return None
    return match.group(1).strip()


def _excerpt(text: str, limit: int = 140) -> str:
    compact = " ".join(text.split())
    if not compact:
        return "the claim as stated"
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip() + "…"


def _dump(payload: dict) -> str:
    # Round-trip so the mock stays on the same parser path as live models.
    import json

    raw = json.dumps(payload)
    extract_json_object(raw)
    return raw
