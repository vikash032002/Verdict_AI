from __future__ import annotations

import json
from typing import Any, Iterable

import google.generativeai as genai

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

    genai.configure(api_key=settings.gemini_api_key)

    generation_config: dict[str, Any] = {
        "temperature": 0.2,
        "max_output_tokens": 4000,
    }

    def _normalize_model_name(name: str) -> str:
        normalized = (name or "").strip()
        if normalized.startswith("models/"):
            normalized = normalized[len("models/") :]
        return normalized

    requested_model = _normalize_model_name(settings.gemini_model)

    def _try_create_model(model_name: str) -> tuple[Any, bool]:
        try:
            # Newer google-generativeai versions support `system_instruction`.
            return (
                genai.GenerativeModel(
                    model_name=_normalize_model_name(model_name),
                    system_instruction=EXTRACTION_SYSTEM_PROMPT,
                    generation_config=generation_config,
                ),
                True,
            )
        except TypeError:
            # Older versions don't. We'll inline the "system" content into the prompt.
            return (
                genai.GenerativeModel(
                    model_name=_normalize_model_name(model_name),
                    generation_config=generation_config,
                ),
                False,
            )

    def _list_available_model_names() -> list[str]:
        try:
            models = genai.list_models()
        except Exception:
            return []
        names: list[str] = []
        for m in models or []:
            name = getattr(m, "name", None)
            if isinstance(name, str) and name:
                names.append(_normalize_model_name(name))
        return sorted(set(names))

    def _pick_fallback_model(available: Iterable[str]) -> str | None:
        available_list = list(available)
        if requested_model in available_list:
            return requested_model
        for candidate in ("gemini-1.5-flash", "gemini-1.5-pro", "gemini-pro"):
            for name in available_list:
                if name == candidate or name.startswith(candidate + "-"):
                    return name
        return available_list[0] if available_list else None

    model, supports_system_instruction = _try_create_model(requested_model)

    prompt: Any
    if supports_system_instruction:
        prompt = judgment_text
    else:
        prompt = f"{EXTRACTION_SYSTEM_PROMPT}\n\nJUDGMENT TEXT:\n{judgment_text}"

    try:
        response = model.generate_content(prompt)
    except Exception as e:
        # Common case: model name not found (HTTP 404 under the hood).
        msg = str(e)
        if "404" in msg or "Not Found" in msg or "not found" in msg.lower():
            available = _list_available_model_names()
            fallback = _pick_fallback_model(available)
            if fallback and fallback != requested_model:
                model, supports_system_instruction = _try_create_model(fallback)
                if supports_system_instruction:
                    prompt = judgment_text
                else:
                    prompt = f"{EXTRACTION_SYSTEM_PROMPT}\n\nJUDGMENT TEXT:\n{judgment_text}"
                response = model.generate_content(prompt)
            else:
                hint = (
                    f"Configured model '{settings.gemini_model}' looks invalid. "
                    f"Available models: {available!r}" if available else
                    f"Configured model '{settings.gemini_model}' looks invalid, and listing models failed."
                )
                raise RuntimeError(hint) from e
        else:
            raise

    text_content = getattr(response, "text", None)
    if not text_content:
        raise ValueError("Empty response from Gemini")
    
    return _extract_json(text_content)
