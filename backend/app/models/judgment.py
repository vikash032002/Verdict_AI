from __future__ import annotations

import enum
from datetime import date, datetime

from sqlalchemy import Boolean, Date, DateTime, Enum, Float, ForeignKey, Integer, JSON, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class JudgmentStatus(str, enum.Enum):
    pending_extraction = "pending_extraction"
    pending_verification = "pending_verification"
    verified = "verified"
    rejected = "rejected"


class ExtractedElementType(str, enum.Enum):
    direction = "direction"
    deadline = "deadline"
    party = "party"
    case_metadata = "case_metadata"
    responsible_dept = "responsible_dept"


class VerificationStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    edited = "edited"
    rejected = "rejected"


class ResponseCategory(str, enum.Enum):
    compliance = "compliance"
    appeal = "appeal"
    legal_consultation = "legal_consultation"


class Judgment(Base):
    __tablename__ = "judgments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    case_number: Mapped[str | None] = mapped_column(Text)
    court_name: Mapped[str | None] = mapped_column(Text)
    judgment_date: Mapped[date | None] = mapped_column(Date)
    pdf_path: Mapped[str] = mapped_column(Text, nullable=False)
    raw_text: Mapped[str] = mapped_column(Text, nullable=False, default="")
    status: Mapped[JudgmentStatus] = mapped_column(
        Enum(JudgmentStatus), default=JudgmentStatus.pending_extraction, nullable=False, index=True
    )
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    extracted_elements: Mapped[list["ExtractedElement"]] = relationship(
        back_populates="judgment", cascade="all, delete-orphan"
    )
    action_plan: Mapped["ActionPlan | None"] = relationship(
        back_populates="judgment", cascade="all, delete-orphan", uselist=False
    )
    audit_logs: Mapped[list["AuditLog"]] = relationship(back_populates="judgment", cascade="all, delete-orphan")


class ExtractedElement(Base):
    __tablename__ = "extracted_elements"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    judgment_id: Mapped[int] = mapped_column(ForeignKey("judgments.id"), nullable=False, index=True)
    element_type: Mapped[ExtractedElementType] = mapped_column(Enum(ExtractedElementType), nullable=False, index=True)
    extracted_value: Mapped[str] = mapped_column(Text, nullable=False)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=False)
    source_page: Mapped[int | None] = mapped_column(Integer)
    source_bbox: Mapped[dict | None] = mapped_column(JSON)
    source_quote: Mapped[str | None] = mapped_column(Text)
    verification_status: Mapped[VerificationStatus] = mapped_column(
        Enum(VerificationStatus), default=VerificationStatus.pending, nullable=False, index=True
    )
    verified_value: Mapped[str | None] = mapped_column(Text)
    verified_by: Mapped[int | None] = mapped_column(ForeignKey("users.id"))
    verified_at: Mapped[datetime | None] = mapped_column(DateTime)

    judgment: Mapped[Judgment] = relationship(back_populates="extracted_elements")


class ActionPlan(Base):
    __tablename__ = "action_plans"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    judgment_id: Mapped[int] = mapped_column(ForeignKey("judgments.id"), nullable=False, unique=True, index=True)
    response_category: Mapped[ResponseCategory] = mapped_column(Enum(ResponseCategory), nullable=False)
    action_nature: Mapped[str] = mapped_column(Text, nullable=False)
    responsible_department: Mapped[str] = mapped_column(Text, nullable=False)
    deadline_date: Mapped[date | None] = mapped_column(Date)
    working_days_remaining: Mapped[int | None] = mapped_column(Integer)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, index=True)
    generated_summary: Mapped[str] = mapped_column(Text, nullable=False)

    judgment: Mapped[Judgment] = relationship(back_populates="action_plan")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    judgment_id: Mapped[int] = mapped_column(ForeignKey("judgments.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    action: Mapped[str] = mapped_column(Text, nullable=False)
    element_id: Mapped[int | None] = mapped_column(ForeignKey("extracted_elements.id"))
    old_value: Mapped[str | None] = mapped_column(Text)
    new_value: Mapped[str | None] = mapped_column(Text)
    timestamp: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, nullable=False)

    judgment: Mapped[Judgment] = relationship(back_populates="audit_logs")

