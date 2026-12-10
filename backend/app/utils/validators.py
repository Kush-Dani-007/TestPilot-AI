"""Input validation helpers for API endpoints, descriptions, and JSON payloads."""

import json
import re
from typing import Any, Optional, Union


ENDPOINT_PATTERN = re.compile(r"^(/|https?://)[A-Za-z0-9\-._~:/?#\[\]@!$&'()*+,;=%{}]+$")


def validate_endpoint_value(endpoint: str) -> str:
    """Validate and normalize a REST API endpoint path or URL."""
    cleaned = endpoint.strip()
    if not cleaned:
        raise ValueError("API endpoint or URL is required.")
    if len(cleaned) > 500:
        raise ValueError("API endpoint or URL must be 500 characters or fewer.")
    if not ENDPOINT_PATTERN.match(cleaned):
        raise ValueError(
            "Endpoint must start with '/' (e.g. /api/users) or 'http(s)://' and contain valid URL characters."
        )
    return cleaned


def validate_description_value(description: str) -> str:
    """Validate the API functionality description."""
    cleaned = description.strip()
    if not cleaned:
        raise ValueError("API description is required.")
    if len(cleaned) < 5:
        raise ValueError("API description must be at least 5 characters long.")
    if len(cleaned) > 5000:
        raise ValueError("API description must be 5000 characters or fewer.")
    return cleaned


def validate_optional_json_body(
    body: Optional[Union[dict, list, str]]
) -> Optional[Union[dict, list]]:
    """Validate optional request body and parse JSON string if provided."""
    if body is None:
        return None
    if isinstance(body, (dict, list)):
        return body
    if isinstance(body, str):
        stripped = body.strip()
        if not stripped:
            return None
        try:
            parsed: Any = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Request body must be valid JSON: {exc.msg}") from exc
        if not isinstance(parsed, (dict, list)):
            raise ValueError("Request body JSON must be an object or array.")
        return parsed
    raise ValueError("Request body must be a valid JSON object, array, or JSON string.")
