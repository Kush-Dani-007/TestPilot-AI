"""Pydantic request schemas."""

from enum import Enum
from typing import Optional, Union

from pydantic import BaseModel, Field, field_validator

from app.utils.validators import (
    validate_description_value,
    validate_endpoint_value,
    validate_optional_json_body,
)


class HttpMethod(str, Enum):
    """Supported HTTP methods."""

    GET = "GET"
    POST = "POST"
    PUT = "PUT"
    PATCH = "PATCH"
    DELETE = "DELETE"


class TestCaseGenerateRequest(BaseModel):
    """Payload for generating REST API test cases."""

    method: HttpMethod = Field(..., description="HTTP method for the target API")
    endpoint: str = Field(..., description="Target API endpoint path or URL")
    description: str = Field(..., description="Functional description of the API")
    request_body: Optional[Union[dict, list, str]] = Field(
        default=None,
        description="Optional JSON request body example",
    )
    api_key: Optional[str] = Field(
        default=None,
        exclude=True,
        repr=False,
        description="Optional client-provided Groq API key",
    )

    @field_validator("endpoint")
    @classmethod
    def check_endpoint(cls, value: str) -> str:
        return validate_endpoint_value(value)

    @field_validator("description")
    @classmethod
    def check_description(cls, value: str) -> str:
        return validate_description_value(value)

    @field_validator("request_body")
    @classmethod
    def check_request_body(
        cls, value: Optional[Union[dict, list, str]]
    ) -> Optional[Union[dict, list]]:
        return validate_optional_json_body(value)
