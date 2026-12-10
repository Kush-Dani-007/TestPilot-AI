"""API routes for health checks and test case generation."""

from typing import Optional

from fastapi import APIRouter, Depends, Header

from app.core.config import Settings, get_settings
from app.schemas.request import TestCaseGenerateRequest
from app.schemas.response import HealthResponse, TestCaseGenerateResponse
from app.services.test_case_service import TestCaseService

router = APIRouter(prefix="/api", tags=["TestPilot AI"])


def get_test_case_service(settings: Settings = Depends(get_settings)) -> TestCaseService:
    """Dependency provider for TestCaseService."""
    return TestCaseService(settings=settings)


@router.get("/health", response_model=HealthResponse)
async def health_check(settings: Settings = Depends(get_settings)) -> HealthResponse:
    """Return service health and configuration status without exposing secrets."""
    key = settings.groq_api_key.strip()
    groq_configured = bool(key and key != "your_groq_api_key_here")
    return HealthResponse(
        status="healthy",
        service=settings.app_name,
        version=settings.app_version,
        groq_configured=groq_configured,
        model=settings.groq_model,
    )


@router.post("/testcases/generate", response_model=TestCaseGenerateResponse)
async def generate_test_cases(
    payload: TestCaseGenerateRequest,
    x_groq_api_key: Optional[str] = Header(default=None, alias="X-Groq-Api-Key"),
    service: TestCaseService = Depends(get_test_case_service),
) -> TestCaseGenerateResponse:
    """Generate structured REST API test cases from endpoint details."""
    return await service.generate_test_cases(payload=payload, header_api_key=x_groq_api_key)
