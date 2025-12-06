"""add record_extra table

Revision ID: 20251202_add_record_extra
Revises: 
Create Date: 2025-12-02 00:00:00
"""

from alembic import op
import sqlalchemy as sa

revision = "20251202_add_record_extra"
down_revision = None
branch_labels = None
depends_on = None

def upgrade() -> None:
    op.create_table(
        "record_extra",
        sa.Column("id", sa.Integer(), primary_key=True, nullable=False),
        sa.Column("record_id", sa.Integer(), nullable=False),
        sa.Column("nb_enfants", sa.Integer(), nullable=True),
        sa.Column("quotient_caf", sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(["record_id"], ["records.id"]),
    )

    op.create_index("ix_record_extra_id", "record_extra", ["id"], unique=False)
    op.create_index(
        "ix_record_extra_record_id",
        "record_extra",
        ["record_id"],
        unique=True,
    )

def downgrade() -> None:
    op.drop_index("ix_record_extra_record_id", table_name="record_extra")
    op.drop_index("ix_record_extra_id", table_name="record_extra")
    op.drop_table("record_extra")
