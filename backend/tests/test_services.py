"""Unit tests for JSON parser, prompt builder, and Groq retry logic."""

import json

import httpx
import pytest

from app.core.config import Settings
from app.schemas.request import HttpMethod, TestCaseGenerateRequest
from app.services.groq_service import GroqService
from app.services.prompt_service import PromptService
from app.utils.json_parser import parse_and_validate_llm_output


def test_parse_markdown_fenced_json() -> None:
    raw = """Here is the test suite:
```json
{
  "assumptions": ["Assumes bearer token auth"],
  "test_cases": [
    {
      "id": "TC-001",
      "title": "Valid request",
      "category": "Positive",
      "description": "Returns 200 OK",
      "request_payload": {"name": "Alice"},
      "expected_status_code": 200,
      "expected_response": {"ok": true},
      "priority": "High"
    }
  ]
}
```"""
    cases, assumptions = parse_and_validate_llm_output(raw)
    assert len(cases) == 1
    assert cases[0].id == "TC-001"
    assert cases[0].expected_status_code == 200
    assert assumptions == ["Assumes bearer token auth"]


def test_parse_empty_raises_value_error() -> None:
    with pytest.raises(ValueError, match="empty"):
        parse_and_validate_llm_output("   ")


def test_prompt_service_includes_request_details() -> None:
    req = TestCaseGenerateRequest(
        method=HttpMethod.POST,
        endpoint="/api/orders",
        description="Creates a new order with items.",
        request_body={"item_id": 42, "qty": 2},
    )
    messages = PromptService.build_messages(req)
    assert len(messages) == 2
    assert messages[0]["role"] == "system"
    assert "/api/orders" in messages[1]["content"]
    assert "POST" in messages[1]["content"]
    assert '"item_id": 42' in messages[1]["content"]


@pytest.mark.asyncio
async def test_groq_service_retries_on_malformed_json() -> None:
    attempts = {"count": 0}
    valid_payload = {
        "assumptions": ["Standard REST JSON"],
        "test_cases": [
            {
                "id": "TC-001",
                "title": "Get users",
                "category": "Positive",
                "description": "Returns user list.",
                "request_payload": None,
                "expected_status_code": 200,
                "expected_response": [],
                "priority": "High",
            }
        ],
    }

    def handler(_request: httpx.Request) -> httpx.Response:
        attempts["count"] += 1
        if attempts["count"] == 1:
            return httpx.Response(
                200,
                json={"choices": [{"message": {"content": "broken { json"}}]},
            )
        return httpx.Response(
            200,
            json={"choices": [{"message": {"content": json.dumps(valid_payload)}}]},
        )

    settings = Settings(groq_model="llama-3.3-70b-versatile")
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    service = GroqService(settings=settings, client=client, max_retries=2)

    cases, assumptions = await service.generate_test_cases(
        api_key="gsk_test",
        messages=[{"role": "user", "content": "test"}],
    )
    assert attempts["count"] == 2
    assert len(cases) == 1
    assert assumptions == ["Standard REST JSON"]
