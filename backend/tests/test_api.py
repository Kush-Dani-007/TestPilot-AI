"""API endpoint tests using FastAPI TestClient and mocked Groq responses."""

import json
from typing import Any, Dict

import httpx
import pytest
from fastapi.testclient import TestClient

from app.api.routes.test_cases import get_test_case_service
from app.core.config import Settings
from app.main import create_app
from app.services.groq_service import GroqService
from app.services.test_case_service import TestCaseService


SAMPLE_LLM_RESPONSE: Dict[str, Any] = {
    "assumptions": [
        "Assumes JSON request and response bodies.",
        "Assumes standard HTTP status codes for REST endpoints.",
    ],
    "test_cases": [
        {
            "id": "TC-001",
            "title": "Create user with valid payload",
            "category": "Positive",
            "description": "Verify user creation succeeds with valid name and email.",
            "request_payload": {"name": "John", "email": "john@example.com"},
            "expected_status_code": 201,
            "expected_response": {"id": 1, "name": "John", "email": "john@example.com"},
            "priority": "High",
        },
        {
            "id": "TC-002",
            "title": "Create user with duplicate email",
            "category": "Negative",
            "description": "Verify duplicate email returns conflict error.",
            "request_payload": {"name": "John", "email": "john@example.com"},
            "expected_status_code": 409,
            "expected_response": {"error": "Email already exists"},
            "priority": "High",
        },
        {
            "id": "TC-003",
            "title": "Missing required email field",
            "category": "Validation",
            "description": "Verify missing email triggers validation error.",
            "request_payload": {"name": "John"},
            "expected_status_code": 400,
            "expected_response": {"error": "email is required"},
            "priority": "High",
        },
        {
            "id": "TC-004",
            "title": "Maximum length name boundary",
            "category": "Edge Case",
            "description": "Verify handling of 255-character name field.",
            "request_payload": {"name": "A" * 255, "email": "long@example.com"},
            "expected_status_code": 201,
            "expected_response": {"status": "created"},
            "priority": "Medium",
        },
    ],
}


def build_mock_client(handler) -> httpx.AsyncClient:
    """Build an httpx.AsyncClient backed by a MockTransport."""
    transport = httpx.MockTransport(handler)
    return httpx.AsyncClient(transport=transport)


def make_test_app(mock_handler, server_key: str = "") -> TestClient:
    """Create a TestClient with overridden TestCaseService using MockTransport."""
    app = create_app()
    settings = Settings(groq_api_key=server_key, groq_model="llama-3.3-70b-versatile")
    mock_client = build_mock_client(mock_handler)
    groq_service = GroqService(settings=settings, client=mock_client, max_retries=1)
    service = TestCaseService(settings=settings, groq_service=groq_service)

    app.dependency_overrides[get_test_case_service] = lambda: service
    return TestClient(app)


def test_health_endpoint() -> None:
    app = create_app()
    client = TestClient(app)
    res = client.get("/api/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["service"] == "TestPilot AI"
    assert "groq_configured" in data


@pytest.mark.parametrize("method", ["GET", "POST", "PUT", "PATCH", "DELETE"])
def test_generate_all_http_methods(method: str) -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(SAMPLE_LLM_RESPONSE)}}]},
        )

    client = make_test_app(handler)
    payload = {
        "method": method,
        "endpoint": "/api/users",
        "description": "Manages user resources in the system.",
    }
    res = client.post(
        "/api/testcases/generate",
        json=payload,
        headers={"X-Groq-Api-Key": "gsk_test_key"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["success"] is True
    assert data["metadata"]["method"] == method
    assert data["metadata"]["is_mock"] is False
    assert data["category_counts"]["total"] == 4
    assert data["category_counts"]["positive"] == 1
    assert data["category_counts"]["negative"] == 1
    assert data["category_counts"]["validation"] == 1
    assert data["category_counts"]["edge_case"] == 1


def test_missing_required_fields() -> None:
    app = create_app()
    client = TestClient(app)
    res = client.post(
        "/api/testcases/generate",
        json={"method": "POST", "endpoint": "/api/users", "description": ""},
    )
    assert res.status_code == 422
    assert res.json()["success"] is False


def test_invalid_endpoint() -> None:
    app = create_app()
    client = TestClient(app)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "GET",
            "endpoint": "not-a-valid-endpoint",
            "description": "Fetches user list from the database.",
        },
    )
    assert res.status_code == 422
    assert "Endpoint must start with" in res.json()["detail"]


def test_invalid_json_body() -> None:
    app = create_app()
    client = TestClient(app)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "POST",
            "endpoint": "/api/users",
            "description": "Creates a new user account.",
            "request_body": "{invalid json",
        },
    )
    assert res.status_code == 422
    assert "valid JSON" in res.json()["detail"]


def test_missing_api_key_returns_401() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        raise AssertionError("Groq should not be called when API key is missing")

    client = make_test_app(handler, server_key="")
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "POST",
            "endpoint": "/api/users",
            "description": "Creates a new user account.",
        },
    )
    assert res.status_code == 401
    assert "Groq API key is required" in res.json()["detail"]


def test_invalid_api_key_from_groq_returns_401() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(401, json={"error": {"message": "Invalid API Key"}})

    client = make_test_app(handler)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "POST",
            "endpoint": "/api/users",
            "description": "Creates a new user account.",
        },
        headers={"X-Groq-Api-Key": "gsk_invalid"},
    )
    assert res.status_code == 401
    assert "Invalid Groq API key" in res.json()["detail"]


def test_groq_rate_limit_returns_429() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(429, json={"error": {"message": "Rate limit exceeded"}})

    client = make_test_app(handler)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "GET",
            "endpoint": "/api/users",
            "description": "Lists all registered users.",
        },
        headers={"X-Groq-Api-Key": "gsk_test"},
    )
    assert res.status_code == 429


def test_groq_network_failure_returns_502() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("Connection refused", request=request)

    client = make_test_app(handler)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "GET",
            "endpoint": "/api/users",
            "description": "Lists all registered users.",
        },
        headers={"X-Groq-Api-Key": "gsk_test"},
    )
    assert res.status_code == 502
    assert "Network error" in res.json()["detail"]


def test_groq_timeout_returns_504() -> None:
    def handler(request: httpx.Request) -> httpx.Response:
        raise httpx.ReadTimeout("Timed out", request=request)

    client = make_test_app(handler)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "GET",
            "endpoint": "/api/users",
            "description": "Lists all registered users.",
        },
        headers={"X-Groq-Api-Key": "gsk_test"},
    )
    assert res.status_code == 504


def test_malformed_llm_response_returns_502() -> None:
    def handler(_request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": "Not valid JSON at all"}}]},
        )

    client = make_test_app(handler)
    res = client.post(
        "/api/testcases/generate",
        json={
            "method": "POST",
            "endpoint": "/api/users",
            "description": "Creates a new user account.",
        },
        headers={"X-Groq-Api-Key": "gsk_test"},
    )
    assert res.status_code == 502
    assert "malformed" in res.json()["detail"].lower()
