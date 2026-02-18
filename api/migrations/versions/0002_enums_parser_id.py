"""add parser_id to enums

Revision ID: 0002_enums_parser_id
Revises: 0001_initial_schema
Create Date: 2026-02-18 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0002_enums_parser_id'
down_revision = '0001_initial_schema'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        'enums',
        sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True),
    )
    op.add_column('enums', sa.Column('endianness', sa.String(), nullable=True))
    op.drop_constraint('_config_enum_name_uc', 'enums', type_='unique')
    op.drop_column('enums', 'configuration_id')
    op.create_unique_constraint('_parser_enum_name_uc', 'enums', ['parser_id', 'name'])


def downgrade():
    op.drop_constraint('_parser_enum_name_uc', 'enums', type_='unique')
    op.add_column(
        'enums',
        sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True),
    )
    op.drop_column('enums', 'parser_id')
    op.drop_column('enums', 'endianness')
    op.create_unique_constraint('_config_enum_name_uc', 'enums', ['configuration_id', 'name'])
