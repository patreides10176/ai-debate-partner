"""Shared API client backed by a temporary SQLite database and the mock provider."""

import pytest
from app.core.config import Settings
from app.main import create_app
from fastapi.testclient import TestClient


@pytest.fixture
def client(tmp_path) -> TestClient:
    settings = Settings(
        llm_provider="mock",
        research_provider="mock",
        database_url=f"sqlite:///{tmp_path / 'test.db'}",
        cors_origins="http://localhost:5173",
    )
    application = create_app(settings)
    with TestClient(application) as test_client:
        yield test_client


@pytest.fixture
def user_id(client: TestClient) -> str:
    response = client.post("/api/users", json={"display_name": "Avery"})
    assert response.status_code == 201, response.text
    return response.json()["id"]
