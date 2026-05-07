from __future__ import annotations

from datetime import date, datetime
from typing import Literal

from pydantic import BaseModel


class UploadResponse(BaseModel):
    judgment_id: int


class ExtractedElementOut(BaseModel):
    id: int
    judgment_id: int
    element_type: str
    extracted_value: str
    confidence_score: float
    source_page: int | None
    source_bbox: dict | None
    source_quote: str | None
    verification_status: str
    verified_value: str | None
    verified_by: int | None = None
    verified_at: datetime | None = None

    class Config:
        from_attributes = True


class ActionPlanOut(BaseModel):
    id: int
    judgment_id: int
    response_category: str
    action_nature: str
    responsible_department: str
    deadline_date: date | None
    working_days_remaining: int | None
    is_verified: bool
    generated_summary: str

    class Config:
        from_attributes = True


class JudgmentReviewOut(BaseModel):
    id: int
    case_number: str | None
    court_name: str | None
    judgment_date: date | None
    status: str
    pdf_url: str | None = None
    extracted_elements: list[ExtractedElementOut]
    action_plan: ActionPlanOut | None


class VerifyRequest(BaseModel):
    element_id: int
    action: Literal["approve", "edit", "reject"]
    corrected_value: str | None = None


class VerifyResponse(BaseModel):
    success: bool
    judgment_status: str
    all_elements_decided: bool
