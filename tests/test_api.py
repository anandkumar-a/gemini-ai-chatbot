
import pytest

from fastapi.testclient import TestClient

import app.api.main as api_module


# Fake Gemini service: no real API calls
class FakeGeminiService:

    def __init__(self):
        self.last_usage = {
            "prompt_tokens": 10,
            "response_tokens": 20,
            "total_tokens": 30
        }

    def generate(self, prompt, system_prompt=None, history=None):
        return f"Test response: {prompt}"

    def close(self):
        pass


# Create a fresh test client for each test
@pytest.fixture
def client(monkeypatch):

    monkeypatch.setattr(
        api_module,
        "GeminiService",
        FakeGeminiService
    )

    with TestClient(api_module.app) as test_client:
        yield test_client


# Test root endpoint

def test_root_endpoint(client):

    response = client.get("/")

    assert response.status_code == 200

    # Verify that the root endpoint returns HTML
    assert "text/html" in response.headers["content-type"]

    # Verify that the chatbot page is returned
    assert "Gemini AI Chatbot" in response.text



# Test health endpoint
def test_health_endpoint(client):

    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


# Test session creation
def test_create_session(client):

    response = client.post("/sessions")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert "session_id" in data


# Test chat with a valid session
def test_chat_with_valid_session(client):

    session_response = client.post("/sessions")
    session_id = session_response.json()["session_id"]

    response = client.post(
        "/chat",
        json={
            "session_id": session_id,
            "message": "Hello chatbot"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["message"] == "Test response: Hello chatbot"
    assert data["usage"]["request_count"] == 1


# Test chat with an invalid session
def test_chat_with_invalid_session(client):

    response = client.post(
        "/chat",
        json={
            "session_id": "invalid-session",
            "message": "Hello"
        }
    )

    assert response.status_code == 404


# Test session usage
def test_session_usage(client):

    session_response = client.post("/sessions")
    session_id = session_response.json()["session_id"]

    client.post(
        "/chat",
        json={
            "session_id": session_id,
            "message": "Test message"
        }
    )

    response = client.get(
        f"/sessions/{session_id}/usage"
    )

    assert response.status_code == 200
    assert response.json()["usage"]["request_count"] == 1
    assert response.json()["usage"]["total_tokens"] == 30


# Test session deletion
def test_delete_session(client):

    session_response = client.post("/sessions")
    session_id = session_response.json()["session_id"]

    response = client.delete(
        f"/sessions/{session_id}"
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"


# Test accessing a deleted session
def test_access_deleted_session(client):

    session_response = client.post("/sessions")
    session_id = session_response.json()["session_id"]

    client.delete(f"/sessions/{session_id}")

    response = client.get(
        f"/sessions/{session_id}/usage"
    )

    assert response.status_code == 404


# Test that two sessions have independent histories
def test_session_isolation(client):

    first_session = client.post("/sessions").json()["session_id"]
    second_session = client.post("/sessions").json()["session_id"]

    first_conversation = client.post(
        "/chat",
        json={
            "session_id": first_session,
            "message": "My name is Alex"
        }
    )

    second_conversation = client.post(
        "/chat",
        json={
            "session_id": second_session,
            "message": "My name is Sam"
        }
    )

    assert first_conversation.status_code == 200
    assert second_conversation.status_code == 200

    first_usage = client.get(
        f"/sessions/{first_session}/usage"
    ).json()["usage"]

    second_usage = client.get(
        f"/sessions/{second_session}/usage"
    ).json()["usage"]

    assert first_usage["request_count"] == 1
    assert second_usage["request_count"] == 1


def test_session_history(client):

    session_response = client.post("/sessions")
    session_id = session_response.json()["session_id"]

    client.post(
        "/chat",
        json={
            "session_id": session_id,
            "message": "My name is Alex"
        }
    )

    response = client.get(
        f"/sessions/{session_id}/history"
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert len(data["history"]) == 2
    assert data["history"][0]["role"] == "user"
    assert data["history"][0]["content"] == "My name is Alex"
    assert data["history"][1]["role"] == "assistant"
