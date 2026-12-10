"""Pydantic response schemas."""

from typing import Any, List, Optional

from pydantic import BaseModel, Field


class TestCaseItem(BaseModel):
    """Single structured REST API test case."""

    id: str = Field(..., description="Unique test case identifier, e.g. TC-001")
    title: str = Field(..., description="Short descriptive title")
    category: str = Field(
        ...,
        description="Test category: Positive, Negative, Edge Case, Validation, Boundary, or Security",
    )
    description: str = Field(..., description="Detailed explanation of what is tested")
    request_payload: Optional[Any] = Field(
        default=None,
        description="Request payload or query parameters for the test case",
    )
    expected_status_code: int = Field(
        ...,
        ge=100,
        le=599,
        description="Expected HTTP status code based on API description",
    )
    expected_response: Any = Field(
        ...,
        description="Expected response structure or message",
    )
    priority: str = Field(
        default="Medium",
        description="Test priority: High, Medium, or Low",
    )


class CategoryCounts(BaseModel):
    """Summary counts of generated test cases by category."""

    total: int = 0
    positive: int = 0
    negative: int = 0
    edge_case: int = 0
    validation: int = 0


class GenerationMetadata(BaseModel):
    """Metadata about the test case generation run."""

    method: str
    endpoint: str
    model: str
    assumptions: List[str] = Field(default_factory=list)
    is_mock: bool = False


class TestCaseGenerateResponse(BaseModel):
    """Response payload returned by the test case generation endpoint."""

    success: bool = True
    test_cases: List[TestCaseItem]
    category_counts: CategoryCounts
    metadata: GenerationMetadata


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = "healthy"
    service: str = "TestPilot AI"
    version: str = "1.0"
    groq_configured: bool = False
    model: str
