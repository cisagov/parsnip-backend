"""add conditional tables

Revision ID: 0007_conditionals
Revises: 0006_input_object_field
Create Date: 2026-02-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0007_conditionals'
down_revision = '0006_input_object_field'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('conditional_fields', sa.Column('conditional_and', sa.Boolean(), nullable=True))
    op.add_column('conditional_fields', sa.Column('conditional_or', sa.Boolean(), nullable=True))

    op.create_table(
        'conditional_tuples',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('indicator', sa.String(), nullable=True),
        sa.Column('operator', sa.String(), nullable=True),
        sa.Column('value', sa.Integer(), nullable=True),
        sa.Column('conditional_field_id', sa.Integer(), sa.ForeignKey('conditional_fields.id', ondelete='CASCADE'), nullable=True),
    )

    op.create_table(
        'until_conditionals',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('condition_type', sa.String(), nullable=True),
        sa.Column('indicator', sa.String(), nullable=True),
        sa.Column('minus', sa.Integer(), nullable=True),
        sa.Column('object_field_id', sa.Integer(), sa.ForeignKey('object_fields.id', ondelete='CASCADE'), nullable=True),
    )


def downgrade():
    op.drop_table('until_conditionals')
    op.drop_table('conditional_tuples')
    op.drop_column('conditional_fields', 'conditional_or')
    op.drop_column('conditional_fields', 'conditional_and')
