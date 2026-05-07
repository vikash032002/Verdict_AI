from __future__ import annotations

from datetime import date

from app.database import Base, SessionLocal, engine
from app.models.judgment import ActionPlan, Judgment, JudgmentStatus, ResponseCategory


def run_seed() -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        existing = db.query(Judgment).count()
        if existing > 0:
            return

        j1 = Judgment(
            case_number="WP 1023/2026",
            court_name="Madras High Court",
            judgment_date=date(2026, 4, 10),
            pdf_path="uploads/sample-1.pdf",
            raw_text="Sample seeded judgment text",
            status=JudgmentStatus.verified,
        )
        j2 = Judgment(
            case_number="WA 887/2026",
            court_name="Delhi High Court",
            judgment_date=date(2026, 4, 20),
            pdf_path="uploads/sample-2.pdf",
            raw_text="Sample seeded judgment text",
            status=JudgmentStatus.verified,
        )
        db.add_all([j1, j2])
        db.flush()

        db.add_all(
            [
                ActionPlan(
                    judgment_id=j1.id,
                    response_category=ResponseCategory.compliance,
                    action_nature="record_submission",
                    responsible_department="Revenue Department",
                    deadline_date=date(2026, 5, 20),
                    working_days_remaining=10,
                    is_verified=True,
                    generated_summary="Submit updated land records to court within timeline.",
                ),
                ActionPlan(
                    judgment_id=j2.id,
                    response_category=ResponseCategory.legal_consultation,
                    action_nature="policy_modification",
                    responsible_department="Urban Development",
                    deadline_date=date(2026, 6, 5),
                    working_days_remaining=22,
                    is_verified=True,
                    generated_summary="Review policy note and file compliance affidavit.",
                ),
            ]
        )
        db.commit()
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
