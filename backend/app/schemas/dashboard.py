from __future__ import annotations

from datetime import date

from pydantic import BaseModel


class DashboardItem(BaseModel):
    judgment_id: int
    case_number: str | None
    court_name: str | None
    deadline_date: date | None
    working_days_remaining: int | None
    response_type: str
    department: str
    action_summary: str


class DashboardResponse(BaseModel):
    items: list[DashboardItem]

