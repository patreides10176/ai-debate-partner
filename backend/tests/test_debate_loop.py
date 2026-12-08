"""The debate loop: open a session, exchange turns, cite only mock sources."""

from app.schemas.citation import Source
from app.services.debate import _resolve_citations
from app.services.research import MockResearch
from fastapi.testclient import TestClient


def test_turn_opposes_the_user_and_cites_mock_sources(client: TestClient, user_id: str) -> None:
    created = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": "Universal basic income",
            "user_stance": "The country should adopt a universal basic income",
        },
    )
    assert created.status_code == 201, created.text
    debate = created.json()
    assert debate["status"] == "active"
    assert debate["messages"] == []
    assert "Against the claim" in debate["opponent_stance"]

    turn = client.post(
        f"/api/debates/{debate['id']}/turns",
        json={
            "content": (
                "A universal basic income should exist because it gives everyone "
                "a floor of security."
            )
        },
    )
    assert turn.status_code == 200, turn.text
    body = turn.json()
    assistant = body["assistant_message"]
    assert assistant["role"] == "assistant"
    assert "other side" in assistant["content"].lower()
    assert assistant["citations"], "opponent should attach the sources it cited"
    for citation in assistant["citations"]:
        assert citation["is_mock"] is True
        assert citation["locator"].startswith("mock://")
        assert "http://" not in citation["locator"]
        assert "https://" not in citation["locator"]
        assert "Mock" in citation["publisher"]

    again = client.post(
        f"/api/debates/{debate['id']}/turns",
        json={"content": "Security matters more than the tax cost."},
    )
    assert again.status_code == 200, again.text
    assert len(again.json()["debate"]["messages"]) == 4


def test_closed_debate_rejects_another_turn(client: TestClient, user_id: str) -> None:
    debate_id = _open_and_argue(client, user_id)
    analysis = client.post(f"/api/debates/{debate_id}/analysis")
    assert analysis.status_code == 201, analysis.text

    rejected = client.post(
        f"/api/debates/{debate_id}/turns",
        json={"content": "One more point."},
    )
    assert rejected.status_code == 409


def test_unknown_citation_ids_are_dropped() -> None:
    sources = [
        Source(
            id="src_topic_1",
            title="Mock briefing",
            publisher="Mock Research Desk",
            locator="mock://briefings/topic/tradeoffs",
            snippet="Labeled mock source.",
            is_mock=True,
        )
    ]
    resolved = _resolve_citations(["src_topic_1", "src_made_up", "src_topic_1"], sources)
    assert [source.id for source in resolved] == ["src_topic_1"]


def test_mock_research_never_emits_real_urls() -> None:
    sources = MockResearch().retrieve(
        topic="Four-day work week",
        user_stance="Every employer should adopt it",
        query="productivity always rises",
    )
    assert len(sources) == 3
    for source in sources:
        assert source.is_mock
        assert source.locator.startswith("mock://")
        assert "://" in source.locator
        assert not source.locator.startswith(("http://", "https://"))


def _open_and_argue(client: TestClient, user_id: str) -> str:
    created = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": "City congestion pricing",
            "user_stance": "Congestion pricing is always fair",
        },
    )
    assert created.status_code == 201, created.text
    debate_id = created.json()["id"]
    turn = client.post(
        f"/api/debates/{debate_id}/turns",
        json={
            "content": (
                "Congestion pricing always works and everyone knows it is the only option."
            )
        },
    )
    assert turn.status_code == 200, turn.text
    return debate_id
