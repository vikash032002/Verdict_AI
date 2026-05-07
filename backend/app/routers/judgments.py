from __future__ import annotations

from datetime import date
from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.database import get_db
from app.models.judgment import (
    ActionPlan,
    ExtractedElement,
    ExtractedElementType,
    Judgment,
    JudgmentStatus,
    ResponseCategory,
)
from app.schemas.judgment import JudgmentReviewOut, UploadResponse
from app.services.action_planner import calculate_working_days_remaining
from app.services.llm_analyzer import analyze_judgment_with_gemini
from app.services.pdf_extractor import ensure_uploads_dir, extract_pdf_text

router = APIRouter(prefix="/api/judgments", tags=["judgments"])


@router.post("/upload", response_model=UploadResponse)
async def upload_judgment(file: UploadFile = File(...), db: Session = Depends(get_db)) -> UploadResponse:
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported.")

    uploads_dir = ensure_uploads_dir(settings.uploads_dir)
    filepath = uploads_dir / file.filename
    filepath.write_bytes(await file.read())

    raw_text = extract_pdf_text(str(filepath))
    llm_output = analyze_judgment_with_gemini(raw_text)

    metadata = llm_output.get("case_metadata") or {}
    judgment_date_raw = metadata.get("judgment_date")
    parsed_judgment_date = date.fromisoformat(judgment_date_raw) if judgment_date_raw else None

    judgment = Judgment(
        case_number=metadata.get("case_number"),
        court_name=metadata.get("court_name"),
        judgment_date=parsed_judgment_date,
        pdf_path=str(filepath),
        raw_text=raw_text,
        status=JudgmentStatus.pending_verification,
    )
    db.add(judgment)
    db.flush()

    for direction in llm_output.get("directions") or []:
        db.add(
            ExtractedElement(
                judgment_id=judgment.id,
                element_type=ExtractedElementType.direction,
                extracted_value=(direction.get("text") or "").strip(),
                confidence_score=float(direction.get("confidence") or 0.0),
                source_page=None,
                source_bbox=None,
                source_quote=direction.get("source_quote"),
            )
        )

    for deadline in llm_output.get("deadlines") or []:
        db.add(
            ExtractedElement(
                judgment_id=judgment.id,
                element_type=ExtractedElementType.deadline,
                extracted_value=(deadline.get("deadline_text") or deadline.get("description") or "").strip(),
                confidence_score=float(deadline.get("confidence") or 0.0),
                source_page=None,
                source_bbox=None,
                source_quote=deadline.get("deadline_text"),
            )
        )

    for dept in llm_output.get("responsible_departments") or []:
        dept_str = str(dept).strip()
        if dept_str:
            db.add(
                ExtractedElement(
                    judgment_id=judgment.id,
                    element_type=ExtractedElementType.responsible_dept,
                    extracted_value=dept_str,
                    confidence_score=0.8,
                    source_page=None,
                    source_bbox=None,
                    source_quote=None,
                )
            )

    action_plan_data = llm_output.get("action_plan") or {}
    deadline_date_raw = None
    if llm_output.get("deadlines"):
        deadline_date_raw = (llm_output.get("deadlines") or [{}])[0].get("deadline_date")
    deadline_date = date.fromisoformat(deadline_date_raw) if deadline_date_raw else None

    response_category = action_plan_data.get("response_category") or "legal_consultation"
    action_nature = action_plan_data.get("action_nature") or "other"
    response_category_value = action_plan_data.get("response_category") or "legal_consultation"
    if response_category_value not in [category.value for category in ResponseCategory]:
        response_category_value = "legal_consultation"
    db.add(
        ActionPlan(
            judgment_id=judgment.id,
            response_category=ResponseCategory(response_category_value),
            action_nature=action_nature,
            responsible_department=action_plan_data.get("responsible_department") or "Law Department",
            deadline_date=deadline_date,
            working_days_remaining=calculate_working_days_remaining(deadline_date),
            generated_summary=action_plan_data.get("summary") or "Generated plan unavailable.",
            is_verified=False,
        )
    )

    db.commit()
    return UploadResponse(judgment_id=judgment.id)


@router.get("/{judgment_id}/review", response_model=JudgmentReviewOut)
def get_judgment_review(judgment_id: int, db: Session = Depends(get_db)) -> JudgmentReviewOut:
    judgment = (
        db.query(Judgment)
        .options(joinedload(Judgment.extracted_elements), joinedload(Judgment.action_plan))
        .filter(Judgment.id == judgment_id)
        .first()
    )
    if not judgment:
        raise HTTPException(status_code=404, detail="Judgment not found")

    return JudgmentReviewOut(
        id=judgment.id,
        case_number=judgment.case_number,
        court_name=judgment.court_name,
        judgment_date=judgment.judgment_date,
        status=judgment.status.value,
        pdf_url=f"/api/judgments/{judgment.id}/file",
        extracted_elements=judgment.extracted_elements,
        action_plan=judgment.action_plan,
    )


@router.get("/{judgment_id}/file")
def get_judgment_file(judgment_id: int, db: Session = Depends(get_db)) -> FileResponse:
    judgment = db.query(Judgment).filter(Judgment.id == judgment_id).first()
    if not judgment:
        raise HTTPException(status_code=404, detail="Judgment not found")
    path = Path(judgment.pdf_path)
    if not path.exists():
        raise HTTPException(status_code=404, detail="PDF file not found on disk")
    return FileResponse(path, media_type="application/pdf", filename=path.name)

