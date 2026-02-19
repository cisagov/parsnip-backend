"""allow enum_values.enum_id to be nullable

Revision ID: 0003_enumvalues_nullable_enum_id
Revises: 0002_enums_parser_id
Create Date: 2026-02-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0003_enumvalues_nullable_enum_id'
down_revision = '0002_enums_parser_id'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('enum_values', 'enum_id', existing_type=sa.Integer(), nullable=True)


def downgrade():
    op.alter_column('enum_values', 'enum_id', existing_type=sa.Integer(), nullable=False)
