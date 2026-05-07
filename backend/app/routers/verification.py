from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.judgment import ActionPlan, AuditLog, ExtractedElement, Judgment, JudgmentStatus, VerificationStatus
from app.schemas.judgment import VerifyRequest, VerifyResponse

router = APIRouter(prefix="/api/judgments", tags=["verification"])


@router.post("/{judgment_id}/verify", response_model=VerifyResponse)
def verify_element(judgment_id: int, payload: VerifyRequest, db: Session = Depends(get_db)) -> VerifyResponse:
    judgment = db.query(Judgment).filter(Judgment.id == judgment_id).first()
    if not judgment:
        raise HTTPException(status_code=404, detail="Judgment not found")

    element = (
        db.query(ExtractedElement)
        .filter(ExtractedElement.id == payload.element_id, ExtractedElement.judgment_id == judgment_id)
        .first()
    )
    if not element:
        raise HTTPException(status_code=404, detail="Element not found for this judgment")

    old_value = element.verified_value or element.extracted_value

    if payload.action == "approve":
        element.verification_status = VerificationStatus.approved
        element.verified_value = element.extracted_value
    elif payload.action == "edit":
        if not payload.corrected_value:
            raise HTTPException(status_code=400, detail="corrected_value required for edit")
        element.verification_status = VerificationStatus.edited
        element.verified_value = payload.corrected_value
    else:
        element.verification_status = VerificationStatus.rejected
        element.verified_value = None

    element.verified_by = 1
    element.verified_at = datetime.now(timezone.utc)

    db.add(
        AuditLog(
            judgment_id=judgment_id,
            user_id=1,
            action=payload.action,
            element_id=element.id,
            old_value=old_value,
            new_value=element.verified_value,
        )
    )

    pending = (
        db.query(func.count(ExtractedElement.id))
        .filter(
            ExtractedElement.judgment_id == judgment_id,
            ExtractedElement.verification_status == VerificationStatus.pending,
        )
        .scalar()
    )
    all_elements_decided = pending == 0

    if all_elements_decided:
        judgment.status = JudgmentStatus.verified
        action_plan = db.query(ActionPlan).filter(ActionPlan.judgment_id == judgment_id).first()
        if action_plan:
            action_plan.is_verified = True

    db.commit()
    return VerifyResponse(success=True, judgment_status=judgment.status.value, all_elements_decided=all_elements_decided)

