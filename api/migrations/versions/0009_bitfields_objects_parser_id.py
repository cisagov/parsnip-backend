"""move bitfields and objects to parser_id

Revision ID: 0009_bitfields_objects_parser_id
Revises: 0008_switches_dependencies
Create Date: 2026-02-23 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0009_bitfields_objects_parser_id'
down_revision = '0008_switches_dependencies'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('bitfields') as batch:
        batch.add_column(sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True))
        batch.drop_column('configuration_id')

    with op.batch_alter_table('objects') as batch:
        batch.add_column(sa.Column('parser_id', sa.Integer(), sa.ForeignKey('parsers.parser_id', ondelete='CASCADE'), nullable=True))
        batch.drop_constraint('_config_object_name_uc', type_='unique')
        batch.drop_column('configuration_id')
        batch.create_unique_constraint('_parser_object_name_uc', ['parser_id', 'name'])


def downgrade():
    with op.batch_alter_table('objects') as batch:
        batch.drop_constraint('_parser_object_name_uc', type_='unique')
        batch.add_column(sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True))
        batch.drop_column('parser_id')
        batch.create_unique_constraint('_config_object_name_uc', ['configuration_id', 'name'])

    with op.batch_alter_table('bitfields') as batch:
        batch.add_column(sa.Column('configuration_id', sa.Integer(), sa.ForeignKey('configurations.configuration_id', ondelete='CASCADE'), nullable=True))
        batch.drop_column('parser_id')
