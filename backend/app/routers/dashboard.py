from __future__ import annotations

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.judgment import ActionPlan, Judgment
from app.schemas.dashboard import DashboardItem, DashboardResponse

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("", response_model=DashboardResponse)
def get_dashboard(
    department: str | None = Query(default=None),
    category: str | None = Query(default=None),
    urgency: str | None = Query(default=None),
    db: Session = Depends(get_db),
) -> DashboardResponse:
    query = db.query(ActionPlan, Judgment).join(Judgment, ActionPlan.judgment_id == Judgment.id).filter(ActionPlan.is_verified)

    if department:
        query = query.filter(ActionPlan.responsible_department == department)
    if category:
        query = query.filter(ActionPlan.response_category == category)
    if urgency == "urgent":
        query = query.filter(ActionPlan.working_days_remaining.is_not(None), ActionPlan.working_days_remaining <= 30)

    rows = query.order_by(ActionPlan.working_days_remaining.asc().nulls_last()).all()
    items = [
        DashboardItem(
            judgment_id=judgment.id,
            case_number=judgment.case_number,
            court_name=judgment.court_name,
            deadline_date=plan.deadline_date,
            working_days_remaining=plan.working_days_remaining,
            response_type=plan.response_category.value,
            department=plan.responsible_department,
            action_summary=plan.generated_summary,
        )
        for plan, judgment in rows
    ]
    return DashboardResponse(items=items)

