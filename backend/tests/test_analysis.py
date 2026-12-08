"""Post-debate analysis validates against the schema and updates the profile."""

from fastapi.testclient import TestClient


def test_analysis_shape_and_profile_update(client: TestClient, user_id: str) -> None:
    debate_id = _debate_with_overclaim(client, user_id)

    empty = client.post("/api/debates/missing/analysis")
    assert empty.status_code == 404

    created = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": "Empty session",
            "user_stance": "Nothing has been argued yet",
        },
    )
    assert client.post(f"/api/debates/{created.json()['id']}/analysis").status_code == 400

    response = client.post(f"/api/debates/{debate_id}/analysis")
    assert response.status_code == 201, response.text
    analysis = response.json()
    assert analysis["strongest_points"]
    assert analysis["weakest_points"]
    assert analysis["suggested_improvements"]
    assert analysis["style_observations"]
    assert analysis["session_summary"]
    names = {item["name"] for item in analysis["fallacies"]}
    assert "Hasty generalization" in names
    assert "Bandwagon" in names

    detail = client.get(f"/api/debates/{debate_id}")
    assert detail.status_code == 200
    body = detail.json()
    assert body["status"] == "completed"
    assert body["summary"] == analysis["session_summary"]
    assert body["analysis"]["id"] == analysis["id"]

    again = client.post(f"/api/debates/{debate_id}/analysis")
    assert again.status_code == 409

    profile = client.get(f"/api/users/{user_id}/profile")
    assert profile.status_code == 200, profile.text
    recorded = profile.json()
    assert recorded["session_count"] == 1
    fallacy_labels = {item["label"]: item["count"] for item in recorded["recurring_fallacies"]}
    assert fallacy_labels["Hasty generalization"] == 1
    assert fallacy_labels["Bandwagon"] == 1
    assert recorded["weaknesses"]
    assert recorded["strengths"]


def test_repeated_fallacy_counts_accumulate(client: TestClient, user_id: str) -> None:
    first = _debate_with_overclaim(client, user_id, topic="School uniforms")
    second = _debate_with_overclaim(client, user_id, topic="Homework bans")
    assert client.post(f"/api/debates/{first}/analysis").status_code == 201
    assert client.post(f"/api/debates/{second}/analysis").status_code == 201

    profile = client.get(f"/api/users/{user_id}/profile").json()
    assert profile["session_count"] == 2
    fallacy_labels = {item["label"]: item["count"] for item in profile["recurring_fallacies"]}
    assert fallacy_labels["Hasty generalization"] == 2


def _debate_with_overclaim(
    client: TestClient,
    user_id: str,
    topic: str = "City congestion pricing",
) -> str:
    created = client.post(
        "/api/debates",
        json={
            "user_id": user_id,
            "topic": topic,
            "user_stance": "The policy is always the right one",
        },
    )
    assert created.status_code == 201, created.text
    debate_id = created.json()["id"]
    turn = client.post(
        f"/api/debates/{debate_id}/turns",
        json={"content": "It always works and everyone knows it is the only option."},
    )
    assert turn.status_code == 200, turn.text
    return debate_id
