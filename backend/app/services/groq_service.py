"""Groq LLM API client service with retry, timeout, and error handling."""

from typing import Dict, List, Optional, Tuple

import httpx

from app.core.config import Settings
from app.exceptions.handlers import (
    GroqAuthError,
    GroqRateLimitError,
    GroqServiceError,
    GroqTimeoutError,
)
from app.schemas.response import TestCaseItem
from app.utils.json_parser import parse_and_validate_llm_output


class GroqService:
    """Communicates with Groq's OpenAI-compatible chat completions API."""

    def __init__(
        self,
        settings: Settings,
        client: Optional[httpx.AsyncClient] = None,
        max_retries: int = 2,
    ) -> None:
        self.settings = settings
        self._external_client = client
        self.max_retries = max_retries

    async def _post_completion(
        self,
        api_key: str,
        messages: List[Dict[str, str]],
    ) -> str:
        """Send a single chat completion request to Groq and return raw message content."""
        headers = {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        }
        body = {
            "model": self.settings.groq_model,
            "messages": messages,
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }

        try:
            if self._external_client is not None:
                response = await self._external_client.post(
                    self.settings.groq_api_url,
                    headers=headers,
                    json=body,
                    timeout=self.settings.groq_timeout_seconds,
                )
            else:
                async with httpx.AsyncClient(timeout=self.settings.groq_timeout_seconds) as client:
                    response = await client.post(
                        self.settings.groq_api_url,
                        headers=headers,
                        json=body,
                    )
        except httpx.TimeoutException as exc:
            raise GroqTimeoutError() from exc
        except httpx.RequestError as exc:
            raise GroqServiceError(
                "Network error while contacting Groq API. Please check your connection and try again."
            ) from exc

        if response.status_code in (401, 403):
            raise GroqAuthError()
        if response.status_code == 429:
            raise GroqRateLimitError()
        if response.status_code >= 400:
            raise GroqServiceError(
                f"Groq API returned an error (status {response.status_code})."
            )

        try:
            data = response.json()
        except ValueError as exc:
            raise GroqServiceError("Groq API returned invalid JSON.") from exc

        choices = data.get("choices")
        if not isinstance(choices, list) or not choices:
            raise GroqServiceError("Groq API returned an empty response with no choices.")

        content = choices[0].get("message", {}).get("content", "")
        if not isinstance(content, str) or not content.strip():
            raise GroqServiceError("Groq API returned empty message content.")

        return content

    async def generate_test_cases(
        self,
        api_key: str,
        messages: List[Dict[str, str]],
    ) -> Tuple[List[TestCaseItem], List[str]]:
        """Call Groq API and parse/validate response with limited retries for malformed JSON."""
        last_error: Optional[Exception] = None

        for attempt in range(self.max_retries + 1):
            raw_content = await self._post_completion(api_key=api_key, messages=messages)
            try:
                return parse_and_validate_llm_output(raw_content)
            except ValueError as exc:
                last_error = exc
                if attempt >= self.max_retries:
                    break

        raise GroqServiceError(
            f"Groq returned malformed test case JSON after retries: {last_error}"
        )
