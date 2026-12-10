"""Utilities for extracting and validating structured JSON from LLM responses."""

import json
import re
from typing import Any, Dict, List, Tuple

from pydantic import ValidationError

from app.schemas.response import TestCaseItem

CODE_FENCE_PATTERN = re.compile(r"```(?:json)?\s*([\s\S]*?)```", re.IGNORECASE)


def strip_markdown_fences(raw_text: str) -> str:
    """Remove markdown code fences if present."""
    stripped = raw_text.strip()
    match = CODE_FENCE_PATTERN.search(stripped)
    if match:
        return match.group(1).strip()
    return stripped


def extract_json_payload(raw_text: str) -> Any:
    """Extract and decode JSON object or array from raw LLM text."""
    if not raw_text or not raw_text.strip():
        raise ValueError("LLM returned an empty response.")

    cleaned = strip_markdown_fences(raw_text)

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        pass

    # Fallback: locate outermost JSON object or array
    obj_start = cleaned.find("{")
    obj_end = cleaned.rfind("}")
    if obj_start != -1 and obj_end > obj_start:
        candidate = cleaned[obj_start : obj_end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError:
            pass

    arr_start = cleaned.find("[")
    arr_end = cleaned.rfind("]")
    if arr_start != -1 and arr_end > arr_start:
        candidate = cleaned[arr_start : arr_end + 1]
        try:
            return json.loads(candidate)
        except json.JSONDecodeError as exc:
            raise ValueError(f"Malformed JSON in LLM response: {exc.msg}") from exc

    raise ValueError("Could not locate valid JSON in LLM response.")


def _normalize_priority(value: Any) -> str:
    text = str(value or "Medium").strip().lower()
    if text == "high":
        return "High"
    if text == "low":
        return "Low"
    return "Medium"


def _normalize_category(value: Any) -> str:
    text = str(value or "Positive").strip()
    lowered = text.lower()
    if "positive" in lowered:
        return "Positive"
    if "negative" in lowered:
        return "Negative"
    if "validation" in lowered:
        return "Validation"
    if "boundary" in lowered:
        return "Boundary"
    if "edge" in lowered:
        return "Edge Case"
    if "auth" in lowered or "security" in lowered:
        return "Security"
    return text.title()


def parse_and_validate_llm_output(raw_text: str) -> Tuple[List[TestCaseItem], List[str]]:
    """Parse raw LLM output into validated TestCaseItem list and assumptions."""
    parsed = extract_json_payload(raw_text)

    assumptions: List[str] = []
    raw_cases: Any

    if isinstance(parsed, dict):
        raw_cases = parsed.get("test_cases")
        raw_assumptions = parsed.get("assumptions", [])
        if isinstance(raw_assumptions, list):
            assumptions = [str(item).strip() for item in raw_assumptions if str(item).strip()]
    elif isinstance(parsed, list):
        raw_cases = parsed
    else:
        raise ValueError("LLM JSON root must be an object containing 'test_cases' or a JSON array.")

    if not isinstance(raw_cases, list) or len(raw_cases) == 0:
        raise ValueError("LLM response did not contain any test cases.")

    validated_cases: List[TestCaseItem] = []
    for index, item in enumerate(raw_cases, start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Test case at index {index} is not a JSON object.")

        normalized_item: Dict[str, Any] = {
            "id": str(item.get("id") or f"TC-{index:03d}").strip(),
            "title": str(item.get("title") or "").strip(),
            "category": _normalize_category(item.get("category")),
            "description": str(item.get("description") or "").strip(),
            "request_payload": item.get("request_payload"),
            "expected_status_code": item.get("expected_status_code"),
            "expected_response": item.get("expected_response"),
            "priority": _normalize_priority(item.get("priority")),
        }

        if not normalized_item["title"] or not normalized_item["description"]:
            raise ValueError(f"Test case {normalized_item['id']} is missing title or description.")

        try:
            validated_cases.append(TestCaseItem(**normalized_item))
        except ValidationError as exc:
            raise ValueError(f"Test case {normalized_item['id']} failed schema validation: {exc.errors()[0]['msg']}") from exc

    return validated_cases, assumptions
