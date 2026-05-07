from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("username", sa.String(length=80), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("username"),
    )
    op.create_index("ix_users_username", "users", ["username"])

    op.create_table(
        "judgments",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("case_number", sa.String(length=80), nullable=True),
        sa.Column("court_name", sa.String(length=120), nullable=True),
        sa.Column("judgment_date", sa.Date(), nullable=True),
        sa.Column("pdf_path", sa.String(length=255), nullable=True),
        sa.Column("raw_text", sa.Text(), nullable=True),
        sa.Column("department", sa.String(length=120), nullable=True),
        sa.Column("title", sa.String(length=200), nullable=True),
        sa.Column(
            "status",
            sa.Enum(
                "pending_extraction",
                "pending_verification",
                "verified",
                "rejected",
                name="judgment_status",
            ),
            nullable=False,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "action_plans",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("judgment_id", sa.String(length=36), nullable=False),
        sa.Column(
            "response_category",
            sa.Enum("compliance", "appeal", "legal_consultation", name="response_category"),
            nullable=False,
        ),
        sa.Column(
            "action_nature",
            sa.Enum(
                "financial_disbursement",
                "record_submission",
                "policy_modification",
                "other",
                name="action_nature",
            ),
            nullable=False,
        ),
        sa.Column("responsible_department", sa.String(length=120), nullable=False),
        sa.Column("deadline_date", sa.Date(), nullable=True),
        sa.Column("working_days_remaining", sa.Integer(), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("generated_summary", sa.Text(), nullable=False),
        sa.Column("urgency_notes", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["judgment_id"], ["judgments.id"], ondelete="CASCADE"),
        sa.UniqueConstraint("judgment_id"),
    )
    op.create_index("ix_action_plans_judgment_id", "action_plans", ["judgment_id"])

    op.create_table(
        "extracted_elements",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("judgment_id", sa.String(length=36), nullable=False),
        sa.Column(
            "element_type",
            sa.Enum(
                "direction",
                "deadline",
                "party",
                "case_metadata",
                "responsible_dept",
                name="element_type",
            ),
            nullable=False,
        ),
        sa.Column("extracted_value", sa.Text(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("source_page", sa.Integer(), nullable=True),
        sa.Column("source_bbox", sa.JSON(), nullable=True),
        sa.Column("source_quote", sa.String(length=200), nullable=True),
        sa.Column(
            "verification_status",
            sa.Enum("pending", "approved", "edited", "rejected", name="verification_status"),
            nullable=False,
        ),
        sa.Column("verified_value", sa.Text(), nullable=True),
        sa.Column("verified_by", sa.String(length=36), nullable=True),
        sa.Column("verified_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["judgment_id"], ["judgments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["verified_by"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_extracted_elements_judgment_id", "extracted_elements", ["judgment_id"])

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.String(length=36), primary_key=True),
        sa.Column("judgment_id", sa.String(length=36), nullable=False),
        sa.Column("user_id", sa.String(length=36), nullable=True),
        sa.Column("action", sa.String(length=80), nullable=False),
        sa.Column("element_id", sa.String(length=36), nullable=True),
        sa.Column("old_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=True),
        sa.Column("timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["judgment_id"], ["judgments.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="SET NULL"),
    )
    op.create_index("ix_audit_logs_judgment_id", "audit_logs", ["judgment_id"])


def downgrade() -> None:
    op.drop_index("ix_audit_logs_judgment_id", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index("ix_extracted_elements_judgment_id", table_name="extracted_elements")
    op.drop_table("extracted_elements")

    op.drop_index("ix_action_plans_judgment_id", table_name="action_plans")
    op.drop_table("action_plans")

    op.drop_table("judgments")

    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")

