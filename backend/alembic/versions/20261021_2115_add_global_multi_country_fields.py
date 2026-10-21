"""Add global multi-country accounting configuration fields to companies

Revision ID: b8e2f17042a1
Revises: dac043609a0e
Create Date: 2026-10-21 21:15:00.000000

"""
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = 'b8e2f17042a1'
down_revision: Union[str, None] = 'dac043609a0e'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column('companies', sa.Column('country', sa.String(length=2), server_default='US', nullable=False))
    op.add_column('companies', sa.Column('date_format', sa.String(length=20), server_default='MM/DD/YYYY', nullable=False))
    op.add_column('companies', sa.Column('number_format', sa.String(length=30), server_default='STANDARD', nullable=False))
    op.add_column('companies', sa.Column('fiscal_year_start_day', sa.Integer(), server_default='1', nullable=False))
    op.add_column('companies', sa.Column('accounting_framework', sa.String(length=50), server_default='US_GAAP', nullable=False))
    op.add_column('companies', sa.Column('industry', sa.String(length=50), server_default='SAAS_TECH', nullable=False))
    op.add_column('companies', sa.Column('tax_label', sa.String(length=50), server_default='Tax', nullable=True))
    op.add_column('companies', sa.Column('tax_rate', sa.Numeric(precision=6, scale=2), server_default='0.00', nullable=True))
    op.add_column('companies', sa.Column('tax_is_inclusive', sa.Boolean(), server_default='false', nullable=False))


def downgrade() -> None:
    op.drop_column('companies', 'tax_is_inclusive')
    op.drop_column('companies', 'tax_rate')
    op.drop_column('companies', 'tax_label')
    op.drop_column('companies', 'industry')
    op.drop_column('companies', 'accounting_framework')
    op.drop_column('companies', 'fiscal_year_start_day')
    op.drop_column('companies', 'number_format')
    op.drop_column('companies', 'date_format')
    op.drop_column('companies', 'country')

