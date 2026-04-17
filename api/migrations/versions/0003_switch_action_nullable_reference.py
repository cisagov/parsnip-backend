"""Relax SwitchAction.reference_type and .scope to nullable

Void/primitive switch actions (e.g. HART-IP's `{name, type: "void"}`) have no
referenced type, so the NOT NULL constraint blocks legitimate seed data.

Revision ID: 0003_switch_action_nullable_reference
Revises: 0002_hart_ip_model_gaps
Create Date: 2026-04-17 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '0003_switch_action_nullable_reference'
down_revision = '0002_hart_ip_model_gaps'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        'switch_actions', 'reference_type',
        existing_type=sa.String(),
        nullable=True,
    )
    op.alter_column(
        'switch_actions', 'scope',
        existing_type=sa.String(),
        nullable=True,
    )


def downgrade():
    op.alter_column(
        'switch_actions', 'scope',
        existing_type=sa.String(),
        nullable=False,
    )
    op.alter_column(
        'switch_actions', 'reference_type',
        existing_type=sa.String(),
        nullable=False,
    )
