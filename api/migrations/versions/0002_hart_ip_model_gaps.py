"""Add missing columns for HART-IP parity

- ConditionalTuple.value: Integer -> String
- Input: add minus column, switch_action_id FK
- SwitchAction: add size, element_type, until_* columns
- Switch: add default_action_id FK

Revision ID: 0002_hart_ip_model_gaps
Revises: 0001_initial_schema
Create Date: 2026-04-16 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


revision = '0002_hart_ip_model_gaps'
down_revision = '0001_initial_schema'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column(
        'conditional_tuples', 'value',
        existing_type=sa.Integer(),
        type_=sa.String(),
        existing_nullable=True,
        postgresql_using='value::text',
    )

    op.add_column('input', sa.Column('minus', sa.Integer(), nullable=True))
    op.add_column('input', sa.Column(
        'switch_action_id', sa.Integer(),
        sa.ForeignKey('switch_actions.id', ondelete='CASCADE'),
        nullable=True,
    ))

    op.add_column('switch_actions', sa.Column('size', sa.Integer(), nullable=True))
    op.add_column('switch_actions', sa.Column('element_type', sa.String(), nullable=True))
    op.add_column('switch_actions', sa.Column('until_condition_type', sa.String(), nullable=True))
    op.add_column('switch_actions', sa.Column('until_indicator', sa.String(), nullable=True))
    op.add_column('switch_actions', sa.Column('until_minus', sa.Integer(), nullable=True))

    op.add_column('switches', sa.Column(
        'default_action_id', sa.Integer(),
        sa.ForeignKey('switch_actions.id', ondelete='SET NULL'),
        nullable=True,
    ))


def downgrade():
    op.drop_column('switches', 'default_action_id')
    op.drop_column('switch_actions', 'until_minus')
    op.drop_column('switch_actions', 'until_indicator')
    op.drop_column('switch_actions', 'until_condition_type')
    op.drop_column('switch_actions', 'element_type')
    op.drop_column('switch_actions', 'size')
    op.drop_column('input', 'switch_action_id')
    op.drop_column('input', 'minus')

    op.alter_column(
        'conditional_tuples', 'value',
        existing_type=sa.String(),
        type_=sa.Integer(),
        existing_nullable=True,
        postgresql_using='value::integer',
    )
