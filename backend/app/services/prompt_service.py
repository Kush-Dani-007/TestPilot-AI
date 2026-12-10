"""Prompt engineering service for REST API test case generation."""

import json
from typing import Dict, List

from app.schemas.request import TestCaseGenerateRequest

SYSTEM_PROMPT = """You are an experienced Senior API Testing Engineer and QA Architect.
Your task is to analyze the provided REST API specification and generate a comprehensive, non-redundant suite of structured test cases.

Coverage requirements:
1. Positive test scenarios (happy path with valid inputs).
2. Negative test scenarios (invalid inputs, non-existent resources, unsupported operations).
3. Edge-case and boundary-value scenarios (empty strings, max lengths, numeric boundaries, special characters).
4. Input validation scenarios (missing required fields, invalid data types, malformed formats).
5. Authentication and authorization scenarios where relevant to the endpoint.

Strict rules:
- Base expected HTTP status codes and expected responses strictly on the supplied API description and standard REST conventions.
- Clearly list any assumptions in the "assumptions" array; never claim expectations were verified against a live server.
- Do not invent undocumented business rules or duplicate scenarios.
- Return ONLY a valid JSON object (no markdown, no prose outside JSON) matching this exact schema:
{
  "assumptions": [
    "string describing an assumption about auth, validation, or response format"
  ],
  "test_cases": [
    {
      "id": "TC-001",
      "title": "Short descriptive title",
      "category": "Positive | Negative | Edge Case | Validation | Boundary | Security",
      "description": "Clear explanation of what this test verifies",
      "request_payload": {},
      "expected_status_code": 200,
      "expected_response": {},
      "priority": "High | Medium | Low"
    }
  ]
}"""


class PromptService:
    """Constructs structured prompts for the Groq LLM API."""

    @staticmethod
    def build_messages(payload: TestCaseGenerateRequest) -> List[Dict[str, str]]:
        """Build OpenAI-compatible chat messages for Groq."""
        body_text = (
            json.dumps(payload.request_body, indent=2)
            if payload.request_body is not None
            else "None provided"
        )

        user_prompt = (
            f"Generate a comprehensive REST API test suite for the following endpoint:\n\n"
            f"HTTP Method: {payload.method.value}\n"
            f"API Endpoint: {payload.endpoint}\n"
            f"API Description: {payload.description}\n"
            f"Optional Request Body Example:\n{body_text}\n\n"
            f"Generate 6 to 10 high-value, distinct test cases covering Positive, Negative, "
            f"Validation, Edge Case / Boundary, and relevant Auth/Security scenarios."
        )

        return [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]
