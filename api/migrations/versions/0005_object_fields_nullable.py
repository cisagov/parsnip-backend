"""make object_fields.object_id nullable and add endianness

Revision ID: 0005_object_fields_nullable
Revises: 0004_bitfield_fields_nullable
Create Date: 2026-02-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0005_object_fields_nullable'
down_revision = '0004_bitfield_fields_nullable'
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column('object_fields', 'object_id', existing_type=sa.Integer(), nullable=True)
    op.add_column('object_fields', sa.Column('endianness', sa.String(), nullable=True))


def downgrade():
    op.drop_column('object_fields', 'endianness')
    op.alter_column('object_fields', 'object_id', existing_type=sa.Integer(), nullable=False)
