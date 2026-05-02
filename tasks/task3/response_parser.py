"""Response parsing helpers for Task 3."""

from __future__ import annotations

import json
import re
from typing import Any


EXPECTED_FIELDS = {"summary", "good", "improvement", "verdict"}
ALLOWED_VERDICTS = {"Aggressive", "Balanced", "Conservative"}


def _extract_json_candidate(raw_text: str) -> str:
    """Extract JSON object text from raw model output."""
    cleaned = raw_text.strip()
    if not cleaned:
        raise ValueError("LLM response is empty.")

    if cleaned.startswith("{") and cleaned.endswith("}"):
        return cleaned

    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if not match:
        raise ValueError("No JSON object found in LLM response.")
    return match.group(0)


def _validate_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate required schema and normalize field strings."""
    missing_fields = EXPECTED_FIELDS - payload.keys()
    if missing_fields:
        missing = ", ".join(sorted(missing_fields))
        raise ValueError(f"Parsed JSON missing required fields: {missing}.")

    normalized: dict[str, Any] = {
        "summary": str(payload["summary"]).strip(),
        "good": str(payload["good"]).strip(),
        "improvement": str(payload["improvement"]).strip(),
        "verdict": str(payload["verdict"]).strip(),
    }
    if normalized["verdict"] not in ALLOWED_VERDICTS:
        allowed = ", ".join(sorted(ALLOWED_VERDICTS))
        raise ValueError(f"Invalid verdict '{normalized['verdict']}'. Allowed: {allowed}.")
    return normalized


def parse_llm_response(raw_text: str) -> dict[str, Any]:
    """Parse and validate JSON response; return graceful error payload on failure."""
    try:
        candidate = _extract_json_candidate(raw_text)
        payload = json.loads(candidate)
        if not isinstance(payload, dict):
            raise ValueError("Parsed JSON root must be an object.")
        validated = _validate_payload(payload)
        return {"ok": True, "data": validated, "error": None}
    except (json.JSONDecodeError, ValueError) as error:
        return {
            "ok": False,
            "data": None,
            "error": str(error),
            "raw_response": raw_text.strip(),
        }


def parse_json_object(raw_text: str) -> dict[str, Any]:
    """Parse any JSON object and return a safe wrapper payload."""
    try:
        candidate = _extract_json_candidate(raw_text)
        payload = json.loads(candidate)
        if not isinstance(payload, dict):
            raise ValueError("Parsed JSON root must be an object.")
        return {"ok": True, "data": payload, "error": None}
    except (json.JSONDecodeError, ValueError) as error:
        return {
            "ok": False,
            "data": None,
            "error": str(error),
            "raw_response": raw_text.strip(),
        }
