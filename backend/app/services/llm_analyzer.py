from __future__ import annotations

import json

import httpx

from ..config import settings

EXTRACTION_SYSTEM_PROMPT = """
You are a legal document analyzer for Indian government compliance.
Given the full text of a High Court judgment, extract the following and return ONLY valid JSON.

Return this exact JSON structure:
{
  "case_metadata": {
    "case_number": "string",
    "court_name": "string",
    "judgment_date": "YYYY-MM-DD or null",
    "petitioner": "string",
    "respondent": "string",
    "bench": "string"
  },
  "directions": [
    {
      "text": "exact directive text",
      "confidence": 0.0,
      "source_quote": "short verbatim quote from judgment (max 100 chars)"
    }
  ],
  "deadlines": [
    {
      "description": "what must happen",
      "deadline_text": "as stated in judgment or 'inferred: 90 days from judgment'",
      "deadline_date": "YYYY-MM-DD or null",
      "is_inferred": true,
      "confidence": 0.0
    }
  ],
  "responsible_departments": ["list of department names"],
  "action_plan": {
    "response_category": "compliance|appeal|legal_consultation",
    "action_nature": "financial_disbursement|record_submission|policy_modification|other",
    "responsible_department": "primary department",
    "summary": "2-3 sentence plain English summary of what the government must do",
    "urgency_notes": "any time-sensitive factors"
  }
}

Confidence scoring rules:
- 0.9-1.0: Explicitly stated with clear, unambiguous language
- 0.7-0.89: Clearly implied but requires minor interpretation
- 0.5-0.69: Inferred from context, needs human review
- Below 0.5: Uncertain, flag for mandatory human review
""".strip()


def _extract_json(text: str) -> dict:
    start = text.find("{")
    end = text.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("Model did not return JSON")
    return json.loads(text[start : end + 1])


def analyze_judgment_with_gemini(judgment_text: str) -> dict:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY not set (configure `gemini_api_key`).")

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{settings.gemini_model}:generateContent"
    )

    payload = {
        "systemInstruction": {"parts": [{"text": EXTRACTION_SYSTEM_PROMPT}]},
        "contents": [{"role": "user", "parts": [{"text": judgment_text}]}],
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4000},
    }

    with httpx.Client(timeout=60.0) as client:
        res = client.post(url, params={"key": settings.gemini_api_key}, json=payload)
        res.raise_for_status()
        data = res.json()

    text_parts: list[str] = []
    for cand in data.get("candidates", []):
        content = cand.get("content") or {}
        for part in content.get("parts") or []:
            if isinstance(part, dict) and isinstance(part.get("text"), str):
                text_parts.append(part["text"])

    combined = "\n".join(text_parts).strip()
    if not combined:
        raise ValueError("Empty response from Gemini")
    return _extract_json(combined)

