"""Orchestration service for generating and summarizing REST API test cases."""

from typing import List, Optional

from app.core.config import Settings
from app.exceptions.handlers import MissingApiKeyError
from app.schemas.request import TestCaseGenerateRequest
from app.schemas.response import (
    CategoryCounts,
    GenerationMetadata,
    TestCaseGenerateResponse,
    TestCaseItem,
)
from app.services.groq_service import GroqService
from app.services.prompt_service import PromptService


def compute_category_counts(test_cases: List[TestCaseItem]) -> CategoryCounts:
    """Calculate summary counts across standard test categories."""
    counts = CategoryCounts(total=len(test_cases))
    for tc in test_cases:
        cat = tc.category.strip().lower()
        if "positive" in cat:
            counts.positive += 1
        elif "negative" in cat:
            counts.negative += 1
        elif "edge" in cat or "boundary" in cat:
            counts.edge_case += 1
        elif "validation" in cat:
            counts.validation += 1
    return counts


class TestCaseService:
    """Coordinates validation, API key resolution, prompt building, and Groq generation."""

    def __init__(
        self,
        settings: Settings,
        groq_service: Optional[GroqService] = None,
    ) -> None:
        self.settings = settings
        self.groq_service = groq_service or GroqService(settings=settings)

    def resolve_api_key(self, client_api_key: Optional[str]) -> str:
        """Resolve Groq API key from client request or server environment."""
        candidate = (client_api_key or "").strip() or self.settings.groq_api_key.strip()
        if not candidate or candidate == "your_groq_api_key_here":
            raise MissingApiKeyError()
        return candidate

    async def generate_test_cases(
        self,
        payload: TestCaseGenerateRequest,
        header_api_key: Optional[str] = None,
    ) -> TestCaseGenerateResponse:
        """Generate structured REST API test cases using Groq LLM."""
        api_key = self.resolve_api_key(header_api_key or payload.api_key)
        messages = PromptService.build_messages(payload)
        test_cases, assumptions = await self.groq_service.generate_test_cases(
            api_key=api_key,
            messages=messages,
        )

        return TestCaseGenerateResponse(
            success=True,
            test_cases=test_cases,
            category_counts=compute_category_counts(test_cases),
            metadata=GenerationMetadata(
                method=payload.method.value,
                endpoint=payload.endpoint,
                model=self.settings.groq_model,
                assumptions=assumptions,
                is_mock=False,
            ),
        )
