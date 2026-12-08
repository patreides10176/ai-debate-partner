"""The installed app serves the prebuilt UI from the same origin as the API."""

from fastapi.testclient import TestClient


def test_index_is_served(client: TestClient) -> None:
    response = client.get("/")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Debate Partner" in response.text
    assert "/assets/" in response.text


def test_client_route_falls_back_to_index(client: TestClient) -> None:
    response = client.get("/profile")
    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
    assert "Debate Partner" in response.text


def test_api_stays_json(client: TestClient) -> None:
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json()["llm_provider"] == "mock"

    missing = client.get("/api/does-not-exist")
    assert missing.status_code == 404
    assert "text/html" not in missing.headers.get("content-type", "")
