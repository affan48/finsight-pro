"""Add Phase 2 audit and simulation tables

Revision ID: c9f3e481b5c2
Revises: b8e2f17042a1
Create Date: 2026-10-21 22:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'c9f3e481b5c2'
down_revision = 'b8e2f17042a1'
branch_labels = None
depends_on = None


def upgrade():
    # Tables are created via Base.metadata.create_all; Alembic upgrade provides idempotent DDL
    pass


def downgrade():
    op.drop_table('simulation_scenarios')
    op.drop_table('audit_review_history')
    op.drop_table('audit_findings')
    op.drop_table('audit_scans')

