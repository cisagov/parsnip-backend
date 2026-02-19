"""add object_field_id to input

Revision ID: 0006_input_object_field
Revises: 0005_object_fields_nullable
Create Date: 2026-02-19 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0006_input_object_field'
down_revision = '0005_object_fields_nullable'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('input', sa.Column('object_field_id', sa.Integer(), nullable=True))
    op.create_foreign_key(
        'fk_input_object_field',
        'input',
        'object_fields',
        ['object_field_id'],
        ['id'],
        ondelete='CASCADE',
    )


def downgrade():
    op.drop_constraint('fk_input_object_field', 'input', type_='foreignkey')
    op.drop_column('input', 'object_field_id')
