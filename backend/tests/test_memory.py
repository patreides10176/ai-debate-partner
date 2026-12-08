"""Past weak spots and session summaries are injected into the next debate."""

from app.prompts.memory import render_memory_context
from app.services.debate import DebateService
from fastapi.testclient import TestClient


def test_render_memory_includes_weak_spots_and_history() -> None:
    class _Profile:
        weaknesses = [{"label": "Skips definitions", "count": 2}]
        recurring_fallacies = [{"label": "Hasty generalization", "count": 2}]
        strengths = [{"label": "States a clear position", "count": 1}]
        style_traits = [{"label": "Direct and assertive.", "count": 1}]

    class _Session:
        topic = "Rent control"
        summary = "The user treated a slogan as evidence."

    text = render_memory_context(_Profile(), [_Session()])
    assert "Skips definitions" in text
    assert "Hasty generalization" in text
    assert "Rent control" in text
    assert "slogan as evidence" in text


def test_render_memory_for_a_first_session() -> None:
    text = render_memory_context(None, [])
    assert "first session" in text
    assert "Do not invent weaknesses" in text


def test_next_debate_prompt_contains_profile_and_summary(client: TestClient, user_id: str) -> None:
    created = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": "Nuclear power",
            "user_stance": "New nuclear plants are always worth building",
        },
    )
    debate_id = created.json()["id"]
    client.post(
        f"/api/debates/{debate_id}/turns",
        json={"content": "New plants always pay off and everyone knows the critics are wrong."},
    )
    analysis = client.post(f"/api/debates/{debate_id}/analysis")
    assert analysis.status_code == 201, analysis.text
    summary = analysis.json()["session_summary"]

    follow_up = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": "High-speed rail",
            "user_stance": "The country should build a national high-speed network",
        },
    )
    assert follow_up.status_code == 201, follow_up.text
    follow_id = follow_up.json()["id"]

    service: DebateService = client.app.state.debate_service
    session = client.app.state.session_factory()
    try:
        debate = service.get_debate(session, follow_id)
        messages, _sources = service.compose_turn_messages(
            session,
            debate,
            "A national network is worth the cost.",
        )
    finally:
        session.close()

    system = messages[0].content
    assert messages[0].role == "system"
    assert "Hasty generalization" in system
    assert "You asserted the claim without pointing at evidence." in system
    assert summary in system
    assert "Nuclear power" in system
    assert "High-speed rail" in system
    assert "Available sources" in system
    assert "mock://" in system
