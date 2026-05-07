"""initial schema

Revision ID: 20260507_0001
Revises:
Create Date: 2026-05-07
"""

from alembic import op
import sqlalchemy as sa


revision = "20260507_0001"
down_revision = None
branch_labels = None
depends_on = None


judgment_status = sa.Enum("pending_extraction", "pending_verification", "verified", "rejected", name="judgmentstatus")
element_type = sa.Enum("direction", "deadline", "party", "case_metadata", "responsible_dept", name="extractedelementtype")
verification_status = sa.Enum("pending", "approved", "edited", "rejected", name="verificationstatus")
response_category = sa.Enum("compliance", "appeal", "legal_consultation", name="responsecategory")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("username", sa.String(length=100), nullable=False, unique=True),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_users_username", "users", ["username"], unique=True)

    op.create_table(
        "judgments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("case_number", sa.Text(), nullable=True),
        sa.Column("court_name", sa.Text(), nullable=True),
        sa.Column("judgment_date", sa.Date(), nullable=True),
        sa.Column("pdf_path", sa.Text(), nullable=False),
        sa.Column("raw_text", sa.Text(), nullable=False),
        sa.Column("status", judgment_status, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
        sa.Column("updated_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_judgments_id", "judgments", ["id"], unique=False)
    op.create_index("ix_judgments_status", "judgments", ["status"], unique=False)

    op.create_table(
        "extracted_elements",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("judgment_id", sa.Integer(), sa.ForeignKey("judgments.id"), nullable=False),
        sa.Column("element_type", element_type, nullable=False),
        sa.Column("extracted_value", sa.Text(), nullable=False),
        sa.Column("confidence_score", sa.Float(), nullable=False),
        sa.Column("source_page", sa.Integer(), nullable=True),
        sa.Column("source_bbox", sa.JSON(), nullable=True),
        sa.Column("source_quote", sa.Text(), nullable=True),
        sa.Column("verification_status", verification_status, nullable=False),
        sa.Column("verified_value", sa.Text(), nullable=True),
        sa.Column("verified_by", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("verified_at", sa.DateTime(), nullable=True),
    )
    op.create_index("ix_extracted_elements_id", "extracted_elements", ["id"], unique=False)
    op.create_index("ix_extracted_elements_judgment_id", "extracted_elements", ["judgment_id"], unique=False)
    op.create_index("ix_extracted_elements_element_type", "extracted_elements", ["element_type"], unique=False)
    op.create_index(
        "ix_extracted_elements_verification_status", "extracted_elements", ["verification_status"], unique=False
    )

    op.create_table(
        "action_plans",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("judgment_id", sa.Integer(), sa.ForeignKey("judgments.id"), nullable=False),
        sa.Column("response_category", response_category, nullable=False),
        sa.Column("action_nature", sa.Text(), nullable=False),
        sa.Column("responsible_department", sa.Text(), nullable=False),
        sa.Column("deadline_date", sa.Date(), nullable=True),
        sa.Column("working_days_remaining", sa.Integer(), nullable=True),
        sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.text("0")),
        sa.Column("generated_summary", sa.Text(), nullable=False),
        sa.UniqueConstraint("judgment_id"),
    )
    op.create_index("ix_action_plans_id", "action_plans", ["id"], unique=False)
    op.create_index("ix_action_plans_judgment_id", "action_plans", ["judgment_id"], unique=True)
    op.create_index("ix_action_plans_is_verified", "action_plans", ["is_verified"], unique=False)

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("judgment_id", sa.Integer(), sa.ForeignKey("judgments.id"), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("action", sa.Text(), nullable=False),
        sa.Column("element_id", sa.Integer(), sa.ForeignKey("extracted_elements.id"), nullable=True),
        sa.Column("old_value", sa.Text(), nullable=True),
        sa.Column("new_value", sa.Text(), nullable=True),
        sa.Column("timestamp", sa.DateTime(), nullable=False),
    )
    op.create_index("ix_audit_logs_id", "audit_logs", ["id"], unique=False)
    op.create_index("ix_audit_logs_judgment_id", "audit_logs", ["judgment_id"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_audit_logs_judgment_id", table_name="audit_logs")
    op.drop_index("ix_audit_logs_id", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index("ix_action_plans_is_verified", table_name="action_plans")
    op.drop_index("ix_action_plans_judgment_id", table_name="action_plans")
    op.drop_index("ix_action_plans_id", table_name="action_plans")
    op.drop_table("action_plans")

    op.drop_index("ix_extracted_elements_verification_status", table_name="extracted_elements")
    op.drop_index("ix_extracted_elements_element_type", table_name="extracted_elements")
    op.drop_index("ix_extracted_elements_judgment_id", table_name="extracted_elements")
    op.drop_index("ix_extracted_elements_id", table_name="extracted_elements")
    op.drop_table("extracted_elements")

    op.drop_index("ix_judgments_status", table_name="judgments")
    op.drop_index("ix_judgments_id", table_name="judgments")
    op.drop_table("judgments")

    op.drop_index("ix_users_username", table_name="users")
    op.drop_table("users")

    response_category.drop(op.get_bind(), checkfirst=False)
    verification_status.drop(op.get_bind(), checkfirst=False)
    element_type.drop(op.get_bind(), checkfirst=False)
    judgment_status.drop(op.get_bind(), checkfirst=False)
