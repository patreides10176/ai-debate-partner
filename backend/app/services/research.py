"""Source retrieval.

The interface is the hook for a real search tool. The mock implementation
returns clearly labeled ``mock://`` locators and never fabricates a URL.
"""

import re
from typing import Protocol

from app.core.errors import ProviderConfigError
from app.schemas.citation import Source


class ResearchProvider(Protocol):
    def retrieve(self, *, topic: str, user_stance: str, query: str, limit: int = 3) -> list[Source]:
        """Return sources relevant to the latest user argument."""


class MockResearch:
    """Stable, obviously fake briefings keyed by the topic slug."""

    name = "mock"

    def retrieve(self, *, topic: str, user_stance: str, query: str, limit: int = 3) -> list[Source]:
        slug = _slug(topic)
        stance_bit = _clip(user_stance, 80)
        query_bit = _clip(query, 80)
        catalog = [
            Source(
                id=f"src_{slug}_1",
                title=f"Mock briefing: tradeoffs on {topic}",
                publisher="Mock Research Desk",
                locator=f"mock://briefings/{slug}/tradeoffs",
                snippet=(
                    f"Labeled mock source. Summarizes costs and alternatives often "
                    f"raised against positions like “{stance_bit}”. Not a real document."
                ),
                is_mock=True,
            ),
            Source(
                id=f"src_{slug}_2",
                title=f"Mock briefing: definitions for {topic}",
                publisher="Mock Research Desk",
                locator=f"mock://briefings/{slug}/definitions",
                snippet=(
                    "Labeled mock source. Lists competing definitions so a debate "
                    "can pin down terms before trading conclusions. Not a real document."
                ),
                is_mock=True,
            ),
            Source(
                id=f"src_{slug}_3",
                title=f"Mock briefing: counter-evidence related to “{query_bit}”",
                publisher="Mock Research Desk",
                locator=f"mock://briefings/{slug}/counterevidence",
                snippet=(
                    "Labeled mock source. Points at the kind of counter-example a "
                    "careful opponent would demand. Not a real document."
                ),
                is_mock=True,
            ),
        ]
        return catalog[: max(1, min(limit, len(catalog)))]


def build_research(provider_name: str) -> ResearchProvider:
    """Select a retriever. Only ``mock`` ships in the MVP."""
    name = provider_name.strip().lower()
    if name in {"mock", "offline"}:
        return MockResearch()
    raise ProviderConfigError(
        f"Unknown RESEARCH_PROVIDER '{provider_name}'. "
        "The MVP ships with mock. Add an adapter that implements ResearchProvider."
    )


def _slug(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return (slug or "topic")[:40]


def _clip(value: str, limit: int) -> str:
    compact = " ".join(value.split())
    if len(compact) <= limit:
        return compact
    return compact[: limit - 1].rstrip() + "…"
